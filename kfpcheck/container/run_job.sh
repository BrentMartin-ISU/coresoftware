#!/bin/bash
# In the container: run_job.sh STACK_SETUP PIN PREFIX REFERENCE_DIR NEVENTS DST OUTDIR
# Runs the reference macro on the pinned stack with the KFParticle build in PREFIX loaded on top of it.
# Reads KFPCHECK_KAPPA_CSV, (offline) KFPCHECK_CONDITIONS and (scenarios) KFPCHECK_SCENARIO from the environment.
setup=$1 pin=$2 prefix=$3 ref=$4 nevents=$5 dst=$6 out=$7
safe='^[A-Za-z0-9_./+-]+$'
for v in "$prefix" "$ref" "$dst" "$out" ${KFPCHECK_SCENARIO:+"$KFPCHECK_SCENARIO"}; do
  [[ $v =~ $safe ]] || { echo "KFPCHECK_ERROR unsafe path: $v"; exit 2; }
done
[[ $nevents =~ ^[1-9][0-9]*$ ]] || { echo "KFPCHECK_ERROR bad event count: $nevents"; exit 2; }
# shellcheck source=/dev/null  # the sPHENIX setup script, whose path is an argument
source "$setup" -n "$pin" >/dev/null 2>&1
source "$(dirname "$setup")/setup_local.sh" "$prefix" >/dev/null 2>&1
cd "$out" || exit 2
root -l -b -q "$ref/Fun4All_HF.C($nevents, \"$dst\", \"$out/\")"
rc=$?
# the job's CPU time and peak memory, from its memory/CPU group (the systemd scope the job runs in)
cg=/sys/fs/cgroup$(cut -d: -f3 /proc/self/cgroup)
{
  awk '$1 == "usage_usec" { printf "cpu_s=%.1f\n", $2 / 1e6 }' "$cg/cpu.stat"
  echo "wall_s=$SECONDS"
  # the group's peak counts page cache too (depends on what ran before): kept for reference, not graded; the
  # graded mem_peak_bytes is the ROOT process's own peak, added by the host from KFPCHECK_MAXRSS
  echo "cgroup_mem_peak_bytes=$(cat "$cg/memory.peak")"
} >"$out/perf.txt" 2>/dev/null
exit "$rc"
