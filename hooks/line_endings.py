"""pre-commit hook "line-endings": CRLF turned into LF in the staged text files, so a Windows tool can't slip CR in.

`line_endings.py FILE...` rewrites each file holding CR to LF, and pre-commit stops the commit because they changed
(add them again). A file that already has CR in the last commit (an upstream file in coresoftware) is not rewritten:
converting it would change every line. It is refused, named, for a hand decision. A CR that is not part of CRLF is
refused too.
"""

import subprocess
import sys
from pathlib import Path


def _committed_has_cr(name: str) -> bool:
    p = subprocess.run(["git", "cat-file", "-p", f"HEAD:{name}"], capture_output=True, check=False)
    return p.returncode == 0 and b"\r" in p.stdout  # not in HEAD: a new file, fixed like any other


def main(files: list[str]) -> int:
    status = 0
    for name in files:
        data = Path(name).read_bytes()
        if b"\r" not in data:
            continue
        status = 1
        if _committed_has_cr(name):
            print(f"line endings: {name} has CR in the last commit too; not rewritten (convert it by hand if wanted)")
            continue
        fixed = data.replace(b"\r\n", b"\n")
        Path(name).write_bytes(fixed)
        lone = " (a lone CR is left: remove it by hand)" if b"\r" in fixed else ""
        print(f"line endings: {name} rewritten to LF, add it again{lone}")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
