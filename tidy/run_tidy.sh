#!/bin/bash
# clang-tidy with the repo's .clang-tidy and the CI job's compiler flags, on one coresoftware checkout.
#   run_tidy.sh [FILE.cc ...]   files relative to the checkout; default: every .cc of offline/packages/KFParticle_sPHENIX
# The checkout is $CORESOFTWARE, else the git top level of the current folder. Machine paths come from
# ../config.local (see ../config.example).
#   stubs/   stand-ins, searched first, for trackbase/ActsGeometry.h, Eigen/Dense and trackbase_historic/
#            TrackAnalysisUtils.h: the real ones need ACTS + Eigen
#   .fwd/    generated forwarding headers for includes whose installed path differs from the repo path
#   -Wall -Werror -Wshadow -Wno-dangling match the CI clang-tidy job. The repo .clang-tidy disables clang-diagnostic-*,
#            so compiler warnings show only because -Werror makes them errors, as in CI. -Wno-error=#warnings: local
#            ROOT headers built for C++17 warn about it. -Wno-nonportable-include-path: Windows' case-insensitive disk.
#   -DHomogeneousField matches AM_CPPFLAGS of the KFParticle_sPHENIX Makefile.am
# HEADER_FILTER=<regex> sets clang-tidy's header filter (default KFParticle_sPHENIX).
# EXTRA_CHECKS=<comma list> adds checks to the repo's list (clang-tidy --checks appends), e.g. from strict-checks.txt.
# Per-file logs go to logs/<file>.log; a one-line count per file is printed.
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -f "$HERE/../config.local" ] || { echo "run_tidy: no $HERE/../config.local (copy config.example)" >&2; exit 2; }
# shellcheck source=/dev/null
source "$HERE/../config.local"
REPO=${CORESOFTWARE:-$(git rev-parse --show-toplevel 2>/dev/null)}
[ -f "$REPO/.clang-tidy" ] || { echo "run_tidy: $REPO is not a coresoftware checkout" >&2; exit 2; }
CT="$LLVM_BIN/clang-tidy.exe"
[ -x "$CT" ] || CT="$LLVM_BIN/clang-tidy"
export PATH="$MINGW64/bin:$PATH"

# forwarding headers: installed include path → file in the repo
fwd="$HERE/.fwd"
mkdir -p "$fwd/calotrigger" "$fwd/dedxfitter"
echo "#include \"$REPO/offline/packages/trigger/TriggerAnalyzer.h\"" >"$fwd/calotrigger/TriggerAnalyzer.h"
echo "#include \"$REPO/offline/packages/trigger/TriggerRunInfo.h\"" >"$fwd/calotrigger/TriggerRunInfo.h"
echo "#include \"$REPO/calibrations/tpc/dEdx/bethe_bloch.h\"" >"$fwd/dedxfitter/bethe_bloch.h"

cd "$REPO" || exit 2
PKG=offline/packages/KFParticle_sPHENIX
files=("$@"); [ ${#files[@]} -eq 0 ] && files=("$PKG"/*.cc)
mkdir -p "$HERE/logs"
extra=(); [ -n "$EXTRA_CHECKS" ] && extra=(--checks="$EXTRA_CHECKS")
for f in "${files[@]}"; do
  log="$HERE/logs/$(basename "$f").log"
  "$CT" "$f" "${extra[@]}" --header-filter="${HEADER_FILTER:-KFParticle_sPHENIX}" -- -Wall -Werror -Wno-error=#warnings \
    -Wno-nonportable-include-path -Wshadow -Wno-dangling -std=c++20 --target=x86_64-w64-mingw32 -D_USE_MATH_DEFINES \
    -DHomogeneousField -isystem "$MINGW64/lib/gcc/x86_64-w64-mingw32/$GCC_VERSION/include" \
    -I"$HERE/stubs" -I"$(dirname "$f")" -I$PKG -Ioffline/framework -Ioffline/packages -Isimulation/g4simulation \
    -Igenerators -I"$fwd" -isystem "$EXT_HEADERS/KFParticle/KFParticle" -isystem "$EXT_HEADERS/HepMC2" \
    -isystem "$EXT_HEADERS/CLHEP-include" -I"$ROOT_INCLUDE" >"$log" 2>&1
  nerr=$(grep -cE ": error:" "$log")
  ncc=$(grep -cE "$(basename "$f"):[0-9]+:[0-9]+: warning:" "$log")
  echo "$(basename "$f"): $ncc warnings in the .cc, $nerr compile errors"
done
