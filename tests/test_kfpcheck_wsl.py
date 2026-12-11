"""The harness's own suite (kfpcheck/tests) runs in WSL, in ~/kfpcheck/venv; this runs it from Windows so one
pytest run covers both sides. Slow: it pays WSL start-up, and later tasks add tests that start real scopes."""
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.slow

DEVTOOLS = Path(__file__).resolve().parent.parent


def test_kfpcheck_suite_in_wsl():
    p = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--cd", str(DEVTOOLS), "--", "bash", "-c",
                        "~/kfpcheck/venv/bin/python -m pytest -q -p no:cacheprovider kfpcheck/tests"],
                       capture_output=True, text=True, timeout=3600)
    assert p.returncode == 0, p.stdout[-3000:] + p.stderr[-2000:]
