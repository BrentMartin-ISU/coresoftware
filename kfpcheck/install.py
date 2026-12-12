"""kfpcheck install: the one-time WSL setup the check needs. It installs the CVMFS client, mounting
sphenix.sdcc.bnl.gov with a capped local cache, and Apptainer, which runs the sPHENIX container.

Every step first looks at what is there, by reading only. When nothing needs changing, it never calls sudo, and
it says so. Every download is pinned by its SHA-256 and checked before anything is installed. The repository key
must sign the repository's whitelist before it is installed.
"""

import hashlib
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path
from typing import Callable

from kfpcheck import config, status
from kfpcheck.errors import Fail

REPO = "sphenix.sdcc.bnl.gov"
ETC = Path("/etc/cvmfs")
APT_SOURCES = Path("/etc/apt/sources.list.d")
CACHE_MB = 8000  # measured 2026-12-10: one full check + one tidy run fill 6.2 GB; about 1.3x that

# Apptainer: digests GitHub publishes for the release assets. The CVMFS release package has no published
# checksum: measured 2026-12-07. If CERN replaces the file, the install stops: check the new file, then update.
APPTAINER_VERSION = "1.6.0"
APPTAINER_SHA256_TRIXIE = "42e6de719fab0f5a1babe1c57f76ca6bcb099383f423453a180a461583e97c12"
APPTAINER_SHA256_PLAIN = "39f4a8f102e1922a90ba13f8b18fb6a0f8cc20958f5c4e51e1926c728fb337be"
CVMFS_RELEASE_URL = "https://cvmrepo.s3.cern.ch/cvmrepo/apt/cvmfs-release-latest_all.deb"
CVMFS_RELEASE_SHA256 = "af7c4dd9c6d1526c798c52603807dff6e81c9cc1e4729bfb4378b8e6a183ef91"


class InstallError(Exception):
    pass


def have(tool: str) -> bool:
    return shutil.which(tool) is not None


def sh(argv: list, check: bool = True) -> subprocess.CompletedProcess:
    """Every outside command goes through here."""
    argv = [str(a) for a in argv]
    p = subprocess.run(argv, capture_output=True, text=True)
    if check and p.returncode != 0:
        detail = (p.stderr or p.stdout).strip().splitlines()
        raise Fail("install", f"{' '.join(argv[:3])} failed{': ' + detail[-1] if detail else ''}")
    return p


def urllib_fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=60) as r:  # noqa: S310  (fixed https/http URLs from this module)
        return r.read()


def verify_key(key: Path, whitelist: bytes) -> str:
    """The key signs the whitelist: its hash line is the sha1 of its body, and the signature recovers that hash.
    The whitelist is text, a '--' line, the hash line, then the binary signature."""
    cut = whitelist.find(b"\n--\n")
    if cut < 0:
        raise InstallError("no '--' line, not a whitelist")
    body, rest = whitelist[: cut + 1], whitelist[cut + 4 :]
    hash_line, _, signature = rest.partition(b"\n")
    if hashlib.sha1(body).hexdigest().encode() != hash_line.strip():
        raise InstallError("hash line is not the hash of the whitelist body")
    p = subprocess.run(
        ["openssl", "pkeyutl", "-verifyrecover", "-pubin", "-inkey", str(key)], input=signature, capture_output=True
    )
    if p.returncode != 0 or p.stdout.strip() != hash_line.strip():
        raise InstallError("signature does NOT match")
    return f"key signs the {REPO} whitelist"


def key_path() -> Path:
    return ETC / "keys" / "sdcc.bnl.gov" / f"{REPO}.pub"


def desired_files(cfg: config.Config) -> dict[Path, bytes]:
    return {
        key_path(): Path(cfg.cvmfs_key).read_bytes(),
        ETC
        / "config.d"
        / f"{REPO}.conf": f'CVMFS_SERVER_URL="{cfg.cvmfs_server}"\nCVMFS_PUBLIC_KEY={key_path()}\n'.encode(),
        ETC / "default.local": (
            f"CVMFS_REPOSITORIES={REPO}\nCVMFS_CLIENT_PROFILE=single\nCVMFS_HTTP_PROXY=DIRECT\n"
            f"CVMFS_QUOTA_LIMIT={CACHE_MB}\n"
        ).encode(),
    }


def _differs(path: Path, content: bytes) -> bool:
    try:
        return path.read_bytes() != content
    except OSError:
        return True


def _autofs_active() -> bool:
    return sh(["systemctl", "is-active", "autofs"], check=False).stdout.strip() == "active"


def plan(cfg: config.Config) -> list[str]:
    """The steps that need a change, found by reading only."""
    steps = []
    if not have("cvmfs2"):
        steps.append("cvmfs client")
    if any(_differs(p, c) for p, c in desired_files(cfg).items()):
        steps.append("cvmfs config")
    if not _autofs_active():
        steps.append("autofs")
    if not have("apptainer"):
        steps.append("apptainer")
    return steps


def _download(fetch: Callable[[str], bytes], url: str, sha256: str, tmp: Path) -> Path:
    data = fetch(url)
    if hashlib.sha256(data).hexdigest() != sha256:
        raise Fail("install", f"checksum mismatch for {url}: not installing")
    path = tmp / url.split("?")[0].rsplit("/", 1)[-1]
    path.write_bytes(data)
    return path


def _cvmfs_client(fetch, tmp: Path, say) -> None:
    deb = _download(fetch, CVMFS_RELEASE_URL, CVMFS_RELEASE_SHA256, tmp)  # verified before anything is installed
    sh(["sudo", "apt-get", "update", "-qq"])
    sh(["sudo", "apt-get", "install", "-y", "-qq", "lsb-release", "fuse3", "autofs"])
    sh(["sudo", "dpkg", "-i", deb])
    sh(["sudo", "apt-get", "update", "-qq"])
    if not re.search(r"Candidate: [0-9]", sh(["apt-cache", "policy", "cvmfs"], check=False).stdout):
        say("install: cvmfs client: no package for this Ubuntu release, using the 24.04 (noble) packages")
        for f in sorted(APT_SOURCES.glob("cvmfs*")):
            if f.is_file():
                sh(["sudo", "sed", "-i", "-E", r"s/\b[a-z]+-prod\b/noble-prod/", f])
        sh(["sudo", "apt-get", "update", "-qq"])
    sh(["sudo", "apt-get", "install", "-y", "-qq", "cvmfs"])
    say(f"install: cvmfs client: installed {sh(['cvmfs2', '--version'], check=False).stdout.strip()}")


def _cvmfs_config(cfg, tmp: Path, say) -> None:
    for path, content in desired_files(cfg).items():
        if not _differs(path, content):
            say(f"install: cvmfs config: {path} unchanged")
            continue
        staged = tmp / path.name
        staged.write_bytes(content)
        sh(["sudo", "install", "-D", "-m", "644", staged, path])
        say(f"install: cvmfs config: wrote {path}")


def _apptainer(fetch, tmp: Path, say) -> None:
    # two builds per release: "-trixie+" for glibc >= 2.38 (Ubuntu 24.04 and later), plain for older ones
    m = re.search(r"(\d+)\.(\d+)\s*$", sh(["ldd", "--version"], check=False).stdout.splitlines()[0])
    new_glibc = m is not None and (int(m.group(1)), int(m.group(2))) >= (2, 38)
    flavour, sha = ("-trixie%2B", APPTAINER_SHA256_TRIXIE) if new_glibc else ("", APPTAINER_SHA256_PLAIN)
    url = (
        f"https://github.com/apptainer/apptainer/releases/download/v{APPTAINER_VERSION}/"
        f"apptainer_{APPTAINER_VERSION}{flavour}_amd64.deb"
    )
    deb = _download(fetch, url, sha, tmp)
    sh(["sudo", "apt-get", "install", "-y", "-qq", deb])


def install(cfg: config.Config, fetch: Callable[[str], bytes] = urllib_fetch, say=print) -> int:
    try:
        config.require(cfg, "cvmfs_key", "cvmfs_server")
    except config.ConfigError as e:
        raise Fail("install", str(e)) from None
    if not Path(cfg.cvmfs_key).is_file():
        raise Fail(
            "install",
            f"no key file {cfg.cvmfs_key}: copy it from the cluster (/etc/cvmfs/keys/sdcc.bnl.gov/{REPO}.pub)",
        )
    whitelist_url = cfg.cvmfs_server.replace("@fqrn@", REPO) + "/.cvmfswhitelist"
    try:
        whitelist = fetch(whitelist_url)
    except OSError as e:
        raise Fail("install", f"key: whitelist download failed ({e})") from None
    try:
        say(f"install: key: {verify_key(Path(cfg.cvmfs_key), whitelist)}")
    except InstallError as e:
        raise Fail("install", f"key: {e}") from None
    steps = plan(cfg)
    tmp = config.WORK / "install-tmp"
    try:
        if not steps:
            say("install: nothing to change")
        else:
            if tmp.exists():
                shutil.rmtree(tmp)
            tmp.mkdir(mode=0o700, parents=True)
            say(f"install: to do: {', '.join(steps)} (sudo asks for your password)")
            sh(["sudo", "-v"])
            if "cvmfs client" in steps:
                _cvmfs_client(fetch, tmp, say)
            if "cvmfs config" in steps:
                _cvmfs_config(cfg, tmp, say)
            if "cvmfs client" in steps or "cvmfs config" in steps:
                # also after a client-only install: removing the package leaves the config files behind
                sh(["sudo", "cvmfs_config", "setup"])
            if "autofs" in steps:
                sh(["sudo", "systemctl", "enable", "--now", "autofs"], check=False)
                say("install: autofs: enabled")
            if "apptainer" in steps:
                _apptainer(fetch, tmp, say)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    mount = config.STACK.parent
    try:
        mounted = any(mount.iterdir())
    except OSError:
        mounted = False
    if not mounted:
        raise Fail("install", f"mount: {mount} is not mounted (try: sudo cvmfs_config probe {REPO})")
    say(f"install: mount: {mount} mounted")
    say(f"install: apptainer: {sh(['apptainer', '--version'], check=False).stdout.strip()}")
    say(f"install: {status.releases_line()}")
    return 0
