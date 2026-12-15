"""vscode/tasks.json: the template copied into coresoftware/.vscode/ (public, so relative paths only)."""

import json
import re
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "vscode" / "tasks.json"
LABELS = [
    "KFP check",
    "KFP check, quick",
    "KFP check, refresh conditions",
    "clang-tidy KFP",
    "dev-tools tests, fast",
]  # the sweep tasks moved out with bug hunting (coresoftware-debug-tools)


def tasks() -> dict:
    return {t["label"]: t for t in json.loads(TEMPLATE.read_text(encoding="utf-8"))["tasks"]}


def test_template_is_json_with_the_five_labels():
    assert list(tasks()) == LABELS


def test_relative_paths_only():
    text = TEMPLATE.read_text(encoding="utf-8")
    assert not re.search(r"[A-Za-z]:[\\/]|Users|/home/", text)


def test_no_distro_named():
    # the tasks run in the default WSL distribution; a name here would be a second copy of devtools_config's
    assert "Ubuntu" not in TEMPLATE.read_text(encoding="utf-8") and '"-d"' not in TEMPLATE.read_text(encoding="utf-8")


def test_tidy_task_has_matcher():
    matcher = tasks()["clang-tidy KFP"]["problemMatcher"]
    assert matcher["base"] == "$gcc" and matcher["fileLocation"] == ["relative", "${workspaceFolder}"]


KFPCHECK = "wsl.exe --cd '${workspaceFolder}/../coresoftware-devtools' -- python3 -m kfpcheck check"


def test_check_task_runs_kfpcheck():
    t = tasks()
    for label, options in [
        ("KFP check", " ${input:checkOptions}"),
        ("KFP check, quick", " --events 50 --no-scenarios"),
        ("KFP check, refresh conditions", " --refresh"),
    ]:
        assert t[label]["options"]["shell"]["executable"] == "powershell.exe"
        assert t[label]["command"] == KFPCHECK + options


SETTINGS = TEMPLATE.parent.parent / ".vscode" / "settings.json"


def test_testing_tab_uses_pytest_from_the_venv():
    # opened as a folder (or added to a workspace), dev-tools shows its tests in VS Code's Testing tab
    s = json.loads(SETTINGS.read_text(encoding="utf-8"))
    assert s["python.testing.pytestEnabled"] is True and s["python.testing.unittestEnabled"] is False
    assert s["python.defaultInterpreterPath"] == "${workspaceFolder}/.venv/Scripts/python.exe"
    assert not re.search(r"[A-Za-z]:[\\/]|Users|/home/", SETTINGS.read_text(encoding="utf-8"))


def test_no_sweep_tasks_or_inputs():
    text = TEMPLATE.read_text(encoding="utf-8")
    assert "sweep" not in text and "audit.py" not in text and "writeup.py" not in text and "cases.py" not in text
