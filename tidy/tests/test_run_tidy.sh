#!/bin/bash
# Tests for tidy/run_tidy.sh: the sPHENIX stack's clang-tidy, run inside WSL from Git Bash, on a throwaway checkout
# holding the real .clang-tidy and planted files. Needs WSL with CVMFS (as kfp_check does). About 2 minutes.
#   bash tidy/tests/test_run_tidy.sh
TIDY=$(cd "$(dirname "$0")/.." && pwd)
REAL=$(git -C "$TIDY" rev-parse --show-toplevel 2>/dev/null)/../coresoftware
pass=0
fail=0
ok() { pass=$((pass + 1)); }
bad() { fail=$((fail + 1)); echo "  FAILED: $1"; }
has() { if grep -qE -- "$2" "$1" 2>/dev/null; then ok; else bad "$3 (no /$2/ in $(basename "$1"))"; fi; }
hasnt() { if grep -qE -- "$2" "$1" 2>/dev/null; then bad "$3 (found /$2/ in $(basename "$1"))"; else ok; fi; }

# the checkout lives under the scratch area of this user, which WSL sees as /mnt/c/...
repo=$(mktemp -d "${LOCALAPPDATA:-$HOME}/Temp/tidytest-XXXXXX") || exit 1
trap 'rm -rf "$repo"' EXIT
cp "$REAL/.clang-tidy" "$repo/" || { echo "  FAILED: no coresoftware checkout next to dev-tools"; exit 1; }
mkdir -p "$repo/pkg"
# a CI-level warning (reserved identifier), a stricter-only one (const local), nothing else
cat >"$repo/pkg/Bad.cc" <<'EOF'
int __reserved_name = 1;
int twice(int a)
{
  int b = 2 * a;
  return b;
}
EOF
cat >"$repo/pkg/Clean.cc" <<'EOF'
#include <TObject.h>
#include <Eigen/Dense>
int one() { return 1; }
EOF
printf '#include <no_such_header.h>\nint z = 0;\n' >"$repo/pkg/Broken.cc"

run() { (cd "$repo" && CORESOFTWARE=$repo EXTRA_CHECKS=${2:-} HEADER_FILTER=pkg timeout 600 bash "$TIDY/run_tidy.sh" "$1" >/dev/null 2>&1); }
log() { echo "$TIDY/logs/$(basename "$1").log"; }

run pkg/Clean.cc
has "$(log Clean.cc)" "LLVM version 20" "the stack's clang-tidy (LLVM 20) ran, recorded in the log"
hasnt "$(log Clean.cc)" ": error:" "ROOT and Eigen headers come from the stack (no stubs, no copies)"

run pkg/Bad.cc
has "$(log Bad.cc)" "^pkg/Bad.cc:1:[0-9]+: warning: .*bugprone-reserved-identifier" "CI warning, with a repo-relative path"
hasnt "$(log Bad.cc)" "misc-const-correctness" "no stricter check unless asked"

run pkg/Bad.cc misc-const-correctness
has "$(log Bad.cc)" "^pkg/Bad.cc:4:[0-9]+: warning: .*misc-const-correctness" "EXTRA_CHECKS adds a stricter check"

run pkg/Broken.cc
has "$(log Broken.cc)" "^pkg/Broken.cc:1:[0-9]+: error: .*no_such_header" "a compile error is logged"

list=$(cd "$repo" && CORESOFTWARE=$repo timeout 300 bash "$TIDY/run_tidy.sh" --list-checks pkg/Clean.cc 2>/dev/null)
grep -qx "hicpp-special-member-functions" <<<"$list" && ok || bad "--list-checks names the repo's hicpp checks (LLVM 20 has them)"
grep -qx "bugprone-reserved-identifier" <<<"$list" && ok || bad "--list-checks prints one check per line"

rm -f "$TIDY"/logs/{Clean,Bad,Broken}.cc.log
echo "  $pass passed, $fail failed"
[ "$fail" -eq 0 ]
