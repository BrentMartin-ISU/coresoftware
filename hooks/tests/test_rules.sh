#!/bin/bash
# Tests for the project rules in pre-commit (R1-R3 KFParticle return codes and exits, R5 private paths and hosts)
# and commit-msg (R4 PR and issue references). Runs the hooks in a throwaway repository; changes nothing else.
#   bash hooks/tests/test_rules.sh
HOOKS=$(cd "$(dirname "$0")/.." && pwd)
pass=0
fail=0
ok() { pass=$((pass + 1)); }
bad() { fail=$((fail + 1)); echo "  FAILED: $1"; }
# expect RC LABEL [TEXT]: the last hook run exited RC (and printed TEXT)
expect() {
  if [ "$rc" != "$1" ]; then bad "$2: exit $rc, expected $1"; sed 's/^/      /' <<<"$out"; return; fi
  if [ -n "${3:-}" ] && ! grep -qF -- "$3" <<<"$out"; then bad "$2: no [$3] in output"; sed 's/^/      /' <<<"$out"; return; fi
  ok
}

repo=$(mktemp -d) || exit 1
trap 'rm -rf "$repo"' EXIT
cfg=$repo.config
printf 'PRIVATE_PATTERNS=secret-gw[.]example\n' >"$cfg"
export DEVTOOLS_CONFIG=$cfg
cd "$repo" || exit 1
git init -q . && git config user.email t@t && git config user.name t && git config core.autocrlf false
kfp=offline/packages/KFParticle_sPHENIX
mkdir -p "$kfp" offline/packages/Other

# base version: InitRun keeps an existing ABORTRUN, which must not be reported (only added lines count)
cat >"$kfp/K.cc" <<'EOF'
int K::Init(PHCompositeNode *topNode)
{
  return Fun4AllReturnCodes::EVENT_OK;
}

int K::InitRun(PHCompositeNode *topNode)
{
  int n = 0;
  return Fun4AllReturnCodes::ABORTRUN;
}
EOF
git add -A && git commit -qm base --no-verify

# reset: back to the base commit; that deletes newly added files, and git removes their emptied folders
precommit() { out=$(bash "$HOOKS/pre-commit" 2>&1); rc=$?; git reset -q --hard; git clean -qfd; mkdir -p offline/packages/Other; }
# stage FILE after replacing line N with TEXT (sed a/c syntax)
edit() { sed -i "$2" "$1" && git add "$1"; }

edit "$kfp/K.cc" '3a\  int ok = 1;'
precommit; expect 0 "a change that adds no rule hit (the old ABORTRUN is not reported)"

edit "$kfp/K.cc" '3a\  return Fun4AllReturnCodes::ABORTEVENT;'
precommit; expect 1 "R1 ABORTEVENT in KFP" "R1"

edit "$kfp/K.cc" '3a\  // never use Fun4AllReturnCodes::ABORTRUN here'
precommit; expect 0 "R1 ignores a comment"

edit "$kfp/K.cc" '3a\  return Fun4AllReturnCodes::DONOTREGISTERSUBSYSTEM;'
precommit; expect 0 "R2 DONOTREGISTERSUBSYSTEM in Init is fine"

edit "$kfp/K.cc" '8a\  if (n) return Fun4AllReturnCodes::DONOTREGISTERSUBSYSTEM;'
precommit; expect 1 "R2 DONOTREGISTERSUBSYSTEM in InitRun" "R2"
grep -qF "K.cc:9" <<<"$out" && ok || bad "R2 names the line (K.cc:9)"

edit "$kfp/K.cc" '8a\  exit(1);'
precommit; expect 1 "R3 exit in KFP" "R3"

edit "$kfp/K.cc" '8a\  m_exitCode = 2; bool exited = false;'
precommit; expect 0 "R3 does not match exit inside a name"

printf 'int f() { return Fun4AllReturnCodes::ABORTRUN; exit(1); }\n' >offline/packages/Other/O.cc
git add -A
precommit; expect 0 "R1-R3 apply to KFParticle only"

printf 'const char *p = "C:/Users/%s/dst/x.root";\n' "$(basename "${USERPROFILE:-$HOME}")" >offline/packages/Other/P.cc
git add -A
precommit; expect 1 "R5 this machine's user folder" "R5"

printf 'const char *p = "/cvmfs/sphenix.sdcc.bnl.gov/x";\n' >offline/packages/Other/Q.cc
git add -A
precommit; expect 0 "R5 allows the CVMFS software path"

printf 'ssh -J secret-gw.example host\n' >notes.txt
git add -A
precommit; expect 1 "R5 a PRIVATE_PATTERNS match from config.local" "R5"

# a large commit (a merge from master can add thousands of lines) must not stall: the first version ran a grep per
# added line and pattern, and took over 300 s on the 5,700 lines of a real refactor
for i in $(seq 3000); do echo "int v$i = $i;"; done >"$kfp/Big.cc"
printf 'const char *p = "/home/%s/x";\n' "${USERNAME:-nobody}" >>"$kfp/Big.cc"
git add -A
t0=$SECONDS
precommit; expect 1 "R5 found in a 3000-line commit" "Big.cc:3001"
[ $((SECONDS - t0)) -le 20 ] && ok || bad "a 3000-line commit took $((SECONDS - t0)) s (limit 20 s)"

# commit-msg
msg=$repo/MSG
commitmsg() { printf '%s\n' "$1" >"$msg"; out=$(bash "$HOOKS/commit-msg" "$msg" 2>&1); rc=$?; }
commitmsg "Fix the dE/dx leak, see PR 4554"; expect 0 "R4 'PR 4554' is fine"
commitmsg "Fix the leak (#4554)"; expect 1 "R4 #number (existing rule)"
commitmsg "See https://github.com/sPHENIX-Collaboration/coresoftware/pull/4554"; expect 1 "R4 a PR link" "link"
commitmsg "See https://github.com/sPHENIX-Collaboration/coresoftware/issues/12"; expect 1 "R4 an issue link" "link"
commitmsg "Follows sPHENIX-Collaboration/coresoftware#4554"; expect 1 "R4 owner/repo#number" "link"
commitmsg "Follows GH-4554"; expect 1 "R4 GH-number" "link"
commitmsg "Port the C# tool, see https://github.com/sPHENIX-Collaboration/coresoftware"; expect 0 "R4 a repo link without a number"

rm -f "$cfg"
echo "  $pass passed, $fail failed"
[ "$fail" -eq 0 ]
