#!/bin/bash
# In the container: build_kfp.sh STACK_SETUP PIN SRC BUILDDIR PREFIX JOBS
# shellcheck source=/dev/null  # the sPHENIX setup script, whose path is an argument
source "$1" -n "$2" >/dev/null 2>&1
# shellcheck source=/dev/null  # setup_local.sh, next to the stack setup
source "$(dirname "$1")/setup_local.sh" "$5" >/dev/null 2>&1  # what an earlier source installed into PREFIX
set -e
cd "$4"
"$3/autogen.sh" --prefix="$5"
make -j"$6" install
