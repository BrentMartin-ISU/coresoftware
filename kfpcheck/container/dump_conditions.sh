#!/bin/bash
# In the container: dump_conditions.sh STACK_SETUP PIN REFERENCE_DIR TAG TIMESTAMP OUTFILE
# shellcheck source=/dev/null  # the sPHENIX setup script, whose path is an argument
source "$1" -n "$2" >/dev/null 2>&1
cd "$3" || exit 1
timeout --kill-after=10 180 root -l -b -q "dump_conditions.C(\"$4\", ${5}UL, \"$6\")"
