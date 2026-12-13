"""kfpcheck.build: the base and new builds. Fast tests replace the container with a fake; the slow ones compile."""

import time

import pytest

from kfpcheck import build, config, jobs, repo

SHA = "a" * 40
OTHER = "b" * 40


@pytest.fixture
def work(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "WORK", tmp_path / "work")
    monkeypatch.setattr(config, "SHM", tmp_path / "shm")
    (tmp_path / "work").mkdir()
    return tmp_path


def fake_container(installs: bool, calls: list, rc: int | None = None):
    def run(name, seconds, binds, script, args, *, log, **kw):
        calls.append((name, seconds, binds, script, list(args)))
        prefix = args[4]
        assert prefix.is_dir(), "the prefix exists (empty) when the build starts"
        if installs:
            (prefix / "lib").mkdir()
            (prefix / "lib" / "libkfparticle_sphenix.so").write_text("lib")
        else:
            (prefix / "half").write_text("a half install")
        log.write_text("make output\n")
        return rc if rc is not None else (0 if installs else 2)

    return run


def test_failed_build_leaves_no_prefix(work, monkeypatch):
    calls = []
    monkeypatch.setattr(jobs, "in_container", fake_container(False, calls))
    src = jobs.shmdir("src-new")
    prefix = config.WORK / "builds" / "new"
    assert build.build(src, prefix, work / "build.log") is False
    assert not prefix.exists()
    name, seconds, binds, script, args = calls[0]
    assert name == "build-new" and seconds == 1800 and script == build.BUILD_SCRIPT
    assert [m for m, _ in binds] == ["rw", "rw", "rw", "ro"] and args[-1] == 4
    assert not list(config.SHM.glob("build-*")), "the build folder in RAM is removed"


def test_nonzero_exit_with_library_fails(work, monkeypatch):
    monkeypatch.setattr(jobs, "in_container", fake_container(True, [], rc=2))  # installed, then make failed
    prefix = config.WORK / "builds" / "new"
    assert build.build(jobs.shmdir("src-new"), prefix, work / "build.log") is False
    assert not prefix.exists()


def test_good_build_and_scope_name(work, monkeypatch):
    calls = []
    monkeypatch.setattr(jobs, "in_container", fake_container(True, calls))
    prefix = build.base_prefix(SHA)
    assert build.build(jobs.shmdir("src-base"), prefix, work / "build.log") is True
    assert (prefix / "lib" / "libkfparticle_sphenix.so").is_file()
    assert calls[0][0] == f"build-base-{config.load().release.replace('.', '_')}-{SHA}"


def recording_container(order: list, libs: dict):
    """Fake container: records each src, checks the prefix is not emptied between sources, installs libs[src.name]."""

    def run(name, seconds, binds, script, args, *, log, **kw):
        src, prefix = args[2], args[4]
        assert prefix.is_dir()
        order.append(
            (src.name, sorted(p.name for p in (prefix / "lib").glob("*")) if (prefix / "lib").is_dir() else [])
        )
        (prefix / "lib").mkdir(exist_ok=True)
        for lib in libs.get(src.name, []):
            (prefix / "lib" / lib).write_text("lib")
        log.write_text("make output\n")
        return 0

    return run


def test_build_all_order(work, monkeypatch):
    order = []
    monkeypatch.setattr(jobs, "in_container", recording_container(order, {"a": ["liba.so"], "b": ["libb.so"]}))
    removed = []
    real_remove = jobs.remove_tree
    monkeypatch.setattr(jobs, "remove_tree", lambda p: (removed.append(p), real_remove(p))[1])
    prefix = config.WORK / "builds" / "stress"
    (prefix / "old").mkdir(parents=True)
    srcs = [work / "a", work / "b"]
    assert build.build_all(srcs, prefix, work / "b.log", ["liba.so", "libb.so"]) is True
    assert order == [("a", []), ("b", ["liba.so"])], "in order, the second sees what the first installed"
    assert removed.count(prefix) == 1 and not (prefix / "old").exists()
    assert (prefix / build.DONE).is_file()


def test_build_all_missing_lib_no_marker(work, monkeypatch):
    monkeypatch.setattr(jobs, "in_container", recording_container([], {"a": ["liba.so"]}))
    prefix = config.WORK / "builds" / "stress"
    assert build.build_all([work / "a", work / "b"], prefix, work / "b.log", ["liba.so", "libb.so"]) is False
    assert not (prefix / build.DONE).exists() and not prefix.exists()


def test_build_all_stops_at_first_failure(work, monkeypatch):
    order = []
    run = recording_container(order, {"a": ["liba.so"]})
    monkeypatch.setattr(jobs, "in_container", lambda *a, **kw: (run(*a, **kw), 3)[1])
    prefix = config.WORK / "builds" / "stress"
    assert build.build_all([work / "a", work / "b"], prefix, work / "b.log", ["liba.so"]) is False
    assert [o[0] for o in order] == ["a"] and not prefix.exists()


def test_build_wrapper_unchanged(work, monkeypatch):
    seen = []
    monkeypatch.setattr(
        build, "build_all", lambda srcs, prefix, log, libs: seen.append((srcs, prefix, log, libs)) or True
    )
    src, prefix = work / "s", work / "p"
    assert build.build(src, prefix, work / "x.log") is True
    assert seen == [([src], prefix, work / "x.log", [build.LIB.name])]
    assert (
        build.STRESS_PREFIX.parts[-2:] == ("builds", "stress") and build.STRESS_PREFIX.parent == build.NEW_PREFIX.parent
    )


def test_cached_base_not_rebuilt(work, monkeypatch):
    calls = []
    monkeypatch.setattr(jobs, "in_container", fake_container(True, calls))
    monkeypatch.setattr(repo, "export_base", lambda sha, dest: (dest / "a.cc").write_text("a"))
    monkeypatch.setattr(repo, "base_sha", lambda override: SHA)
    assert build.ensure_base(SHA, work / "b.log").startswith("built ")
    assert build.ensure_base(SHA, work / "b.log") == "cached"
    assert len(calls) == 1
    assert not (config.SHM / "src-base").exists()


def test_interrupted_build_never_cached(work, monkeypatch):
    """Ctrl+C during make install: the library may already be installed, the rest not. Never "cached" later."""

    def interrupted(name, seconds, binds, script, args, *, log, **kw):
        (args[4] / "lib").mkdir()
        (args[4] / "lib" / "libkfparticle_sphenix.so").write_text("lib")
        raise SystemExit(130)

    monkeypatch.setattr(jobs, "in_container", interrupted)
    monkeypatch.setattr(repo, "export_base", lambda sha, dest: None)
    monkeypatch.setattr(repo, "base_sha", lambda override: SHA)
    with pytest.raises(SystemExit):
        build.ensure_base(SHA, work / "b.log")
    calls = []
    monkeypatch.setattr(jobs, "in_container", fake_container(True, calls))
    assert build.ensure_base(SHA, work / "b.log").startswith("built ")
    assert len(calls) == 1


def test_failed_base_raises(work, monkeypatch):
    monkeypatch.setattr(jobs, "in_container", fake_container(False, []))
    monkeypatch.setattr(repo, "export_base", lambda sha, dest: None)
    with pytest.raises(build.BuildError):
        build.ensure_base(SHA, work / "b.log")
    assert not build.base_prefix(SHA).exists()


def test_prune_keeps_current_and_in_use(work, monkeypatch):
    monkeypatch.setattr(repo, "base_sha", lambda override: SHA)
    builds = config.WORK / "builds"
    current, in_use, old = build.base_prefix(SHA), build.base_prefix(OTHER), builds / "base-ana.1-cccc"
    outside = work / "kfp_check" / "builds" / "base-ana.1-dddd"  # the old harness's folder: never touched
    for d in (current, in_use, old, outside, builds / "new"):
        (d / "lib").mkdir(parents=True)
    (builds / "base-link").symlink_to(outside)
    build.prune_bases(in_use)
    assert current.is_dir() and in_use.is_dir() and (builds / "new").is_dir()
    assert not old.exists()
    assert (outside / "lib").is_dir() and (builds / "base-link").is_symlink()


def test_unresolvable_base_prunes_nothing(work, monkeypatch):
    def no_base(override):
        raise repo.RepoError("no upstream")

    monkeypatch.setattr(repo, "base_sha", no_base)
    old = config.WORK / "builds" / "base-ana.1-cccc"
    old.mkdir(parents=True)
    build.prune_bases(None)
    assert old.is_dir()


def test_bad_release_refused(work, monkeypatch):
    monkeypatch.setattr(config, "load", lambda: config.Config(dst=None, kappa_csv=None, release="../x", distro="U"))
    with pytest.raises(build.BuildError):
        build.base_prefix(SHA)


@pytest.fixture(scope="module")
def real_src(tmp_path_factory):
    src = config.WORK / "test-build-src"
    if src.exists():
        jobs.remove_tree(src)
    repo.export_new(src)
    yield src
    jobs.remove_tree(src)


@pytest.mark.slow
def test_build_working_tree(real_src, tmp_path):
    prefix = config.WORK / "builds" / "test-build"
    t0 = time.time()
    try:
        assert build.build(real_src, prefix, tmp_path / "build.log"), (tmp_path / "build.log").read_text()[-3000:]
        assert (prefix / "lib" / "libkfparticle_sphenix.so").is_file()
        print(f"build took {time.time() - t0:.0f}s")
    finally:
        if prefix.exists():
            jobs.remove_tree(prefix)


@pytest.mark.slow
def test_broken_source_fails(tmp_path):
    broken = config.WORK / "test-build-broken"  # its own export: autogen leaves links in a source it built
    if broken.exists():
        jobs.remove_tree(broken)
    repo.export_new(broken)
    (broken / "KFParticle_sPHENIX.cc").write_text("this is not C++\n")
    prefix = config.WORK / "builds" / "test-broken"
    try:
        assert build.build(broken, prefix, tmp_path / "build.log") is False
        assert not prefix.exists()
    finally:
        jobs.remove_tree(broken)
