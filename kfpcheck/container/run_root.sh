#!/bin/bash
# In the container: run_root.sh STACK_SETUP PIN MACRO_DIR MACRO [ARG...]
# Runs root -l -b -q 'MACRO(ARG, ...)' in MACRO_DIR. MACRO may end in "+" (compile with ACLiC; MACRO_DIR must be
# writable). Every argument must match a strict character set before it reaches the ROOT command line;
# integers are passed bare, everything else as a quoted string.
safe='^[A-Za-z0-9_./+=,-]+$'
# shellcheck source=/dev/null  # the sPHENIX setup script, whose path is an argument
source "$1" -n "$2" >/dev/null 2>&1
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
