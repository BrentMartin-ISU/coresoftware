#!/bin/bash
# In the container: run_root.sh STACK_SETUP PIN MACRO_DIR MACRO [ARG...]
# Runs root -l -b -q 'MACRO(ARG, ...)' in MACRO_DIR. MACRO may end in "+" (compile with ACLiC; MACRO_DIR must be
# writable). Every argument must match a strict character set before it reaches the ROOT command line;
# integers are passed bare, everything else as a quoted string.
# KFPCHECK_LOCAL_PREFIX (optional): a build prefix loaded on top of the stack (setup_local.sh), so a macro can
# R__LOAD_LIBRARY and #include what was installed there. Same character set as the arguments.
safe='^[A-Za-z0-9_./+=,-]+$'
if [[ -n ${KFPCHECK_LOCAL_PREFIX:-} && ! $KFPCHECK_LOCAL_PREFIX =~ $safe ]]; then
  echo "run_root.sh: unsafe KFPCHECK_LOCAL_PREFIX: $KFPCHECK_LOCAL_PREFIX" >&2
  exit 2
fi
# shellcheck source=/dev/null  # the sPHENIX setup script, whose path is an argument
source "$1" -n "$2" >/dev/null 2>&1
if [[ -n ${KFPCHECK_LOCAL_PREFIX:-} ]]; then
  # shellcheck source=/dev/null  # setup_local.sh, next to the stack setup
  source "$(dirname "$1")/setup_local.sh" "$KFPCHECK_LOCAL_PREFIX" >/dev/null 2>&1
fi
dir=$3 macro=$4
shift 4
[[ $macro =~ ^[A-Za-z0-9_]+\.C\+?$ ]] || { echo "run_root.sh: bad macro name: $macro" >&2; exit 2; }
args=""
for a in "$@"; do
  [[ $a =~ $safe ]] || { echo "run_root.sh: unsafe argument: $a" >&2; exit 2; }
  if [[ $a =~ ^-?[0-9]+$ ]]; then args+="${args:+, }$a"; else args+="${args:+, }\"$a\""; fi
done
cd "$dir" || exit 2
exec root -l -b -q "$macro($args)"
