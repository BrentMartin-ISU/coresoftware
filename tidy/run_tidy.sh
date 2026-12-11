#!/bin/bash
# clang-tidy with the repo's .clang-tidy and the CI job's compiler flags, on one coresoftware checkout, using the
# sPHENIX stack's own clang-tidy (LLVM 20, as the CI job's stack) and headers, straight from CVMFS inside WSL.
#   run_tidy.sh [FILE.cc ...]        files relative to the checkout; default: every .cc of offline/packages/KFParticle_sPHENIX
#   run_tidy.sh --list-checks FILE   the checks the repo's .clang-tidy enables for FILE, one per line
# From Git Bash it runs itself again inside WSL (distro $WSL_DISTRO, default Ubuntu); CVMFS mounts there on access.
# Nothing is copied: ROOT, ACTS, Eigen, CLHEP, HepMC, Garfield and the installed sPHENIX headers come from the release
# ($SPHENIX_RELEASE, default ana.590), the repo's own packages from the checkout.
# The checkout is $CORESOFTWARE, else the git top level of the current folder. Settings: ../config.local.
#   .fwd/   generated forwarding headers for includes whose installed path differs from the repo path, so they
#           resolve to the checkout (the change under test) and not to the release
#   -Wall -Werror -Wshadow -Wno-dangling match the CI clang-tidy job. The repo .clang-tidy disables clang-diagnostic-*,
#           so compiler warnings show only because -Werror makes them errors, as in CI.
#   -DHomogeneousField matches AM_CPPFLAGS of the KFParticle_sPHENIX Makefile.am
# HEADER_FILTER=<regex> sets clang-tidy's header filter (default KFParticle_sPHENIX).
# EXTRA_CHECKS=<comma list> adds checks to the repo's list (clang-tidy --checks appends), e.g. from strict-checks.txt.
# Per-file logs go to logs/<file>.log, paths in them relative to the checkout, the clang-tidy version on top;
# a one-line count per file is printed.
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=/dev/null
[ -f "$HERE/../config.local" ] && source "$HERE/../config.local"

case $(uname -s) in
  MINGW* | MSYS* | CYGWIN*)
    # Git Bash: run inside WSL. Paths go over as /mnt/<drive>/..., the settings through WSLENV.
    to_wsl() { local p; p=$(cygpath -u "$1") && sed -E 's|^/([a-zA-Z])/|/mnt/\L\1/|' <<<"$p"; }
    repo=${CORESOFTWARE:-$(git rev-parse --show-toplevel 2>/dev/null)}
    [ -n "$repo" ] || { echo "run_tidy: not in a coresoftware checkout" >&2; exit 2; }
    export CORESOFTWARE_WSL; CORESOFTWARE_WSL=$(to_wsl "$repo")
    export EXTRA_CHECKS HEADER_FILTER
    export WSLENV=CORESOFTWARE_WSL:EXTRA_CHECKS:HEADER_FILTER${WSLENV:+:$WSLENV}
    MSYS_NO_PATHCONV=1 exec wsl.exe -d "${WSL_DISTRO:-Ubuntu}" -- bash "$(to_wsl "$HERE")/run_tidy.sh" "$@"
    ;;
esac

REPO=${CORESOFTWARE_WSL:-${CORESOFTWARE:-$(git rev-parse --show-toplevel 2>/dev/null)}}
[ -f "$REPO/.clang-tidy" ] || { echo "run_tidy: $REPO is not a coresoftware checkout" >&2; exit 2; }
SETUP=${SPHENIX_SETUP:-/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/bin/sphenix_setup.sh}
[ -r "$SETUP" ] || { echo "run_tidy: $SETUP not readable (is CVMFS mounted in WSL?)" >&2; exit 2; }
# shellcheck source=/dev/null  # the stack's environment: OFFLINE_MAIN, ROOTSYS, OPT_SPHENIX, PATH with g++ and clang-tidy
source "$SETUP" -n "${SPHENIX_RELEASE:-ana.590}" >/dev/null 2>&1
CT=$(command -v clang-tidy) || { echo "run_tidy: no clang-tidy in the sPHENIX stack" >&2; exit 2; }
GCC_ROOT=$(dirname "$(dirname "$(command -v g++)")")

cd "$REPO" || exit 2
if [ "${1:-}" = --list-checks ]; then
  "$CT" --list-checks "$2" -- 2>/dev/null | sed -n 's/^ \{1,\}\([a-z].*\)$/\1/p'
  exit 0
fi

# forwarding headers: installed include path → file in the checkout
fwd="$HERE/.fwd"
rm -rf "$fwd"
mkdir -p "$fwd/calotrigger" "$fwd/dedxfitter"
echo "#include \"$REPO/offline/packages/trigger/TriggerAnalyzer.h\"" >"$fwd/calotrigger/TriggerAnalyzer.h"
echo "#include \"$REPO/offline/packages/trigger/TriggerRunInfo.h\"" >"$fwd/calotrigger/TriggerRunInfo.h"
echo "#include \"$REPO/calibrations/tpc/dEdx/bethe_bloch.h\"" >"$fwd/dedxfitter/bethe_bloch.h"

PKG=offline/packages/KFParticle_sPHENIX
files=("$@"); [ ${#files[@]} -eq 0 ] && files=("$PKG"/*.cc)
mkdir -p "$HERE/logs"
extra=(); [ -n "${EXTRA_CHECKS:-}" ] && extra=(--checks="$EXTRA_CHECKS")
version=$("$CT" --version | grep -m1 -i "version")
for f in "${files[@]}"; do
  log="$HERE/logs/$(basename "$f").log"
  {
    echo "# $CT: $version"
    "$CT" "$f" "${extra[@]}" --header-filter="${HEADER_FILTER:-KFParticle_sPHENIX}" -- -Wall -Werror -Wshadow \
      -Wno-dangling -std=c++20 --gcc-toolchain="$GCC_ROOT" -DHomogeneousField \
      -I"$(dirname "$f")" -I$PKG -Ioffline/framework -Ioffline/packages -Isimulation/g4simulation -Igenerators -I"$fwd" \
      -isystem "$OFFLINE_MAIN/include" -isystem "$ROOTSYS/include" -isystem "$OPT_SPHENIX/include" \
      -isystem "$OPT_SPHENIX/include/eigen3" 2>&1
  } | sed "s|^$REPO/||" >"$log"
  nerr=$(grep -cE ": error:" "$log")
  ncc=$(grep -cE "$(basename "$f"):[0-9]+:[0-9]+: warning:" "$log")
  echo "$(basename "$f"): $ncc warnings in the .cc, $nerr compile errors"
done
