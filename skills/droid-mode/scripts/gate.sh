#!/usr/bin/env bash
# Run the project's gate once per tree state. The gate is the command on the "Gate" line of
# docs/agents/project.md, else the "Test, full suite" command from an older setup.
#
#   gate.sh         run the gate in the current checkout. Exit with its status.
#   gate.sh --hook  the plugin's SubagentStop hook, with the hook input on stdin. It gates only a subagent
#                   that worked in a checkout other than the project's, and blocks the stop with exit 2 when
#                   the gate fails there. A tree state that already failed once is let through, so the
#                   agent can stop and report a failure its base already has.
#
# A tree state is the content of the checkout: tracked and untracked files, without ignored files and
# without .audit/, where agents keep evidence, briefs, and decision trails. A commit or a reworded commit
# leaves it unchanged. A pass at a state is recorded, and a second run at the same state skips the gate.
# The record and the last run's output (gate.log) live in droid-stack/ under the checkout's git dir.
# Exit 0 on a pass or a skip, 1 when the gate fails (2 under --hook), 2 when there is no gate to run.
set -u

hook=0
[ "${1:-}" = "--hook" ] && hook=1

say() { printf 'gate: %s\n' "$1" >&2; }
skip() { [ "$hook" = 1 ] && exit 0; say "$1"; exit 2; }

field() { printf '%s' "$input" | sed -n "s/.*\"$1\"[[:space:]]*:[[:space:]]*\"\\([^\"]*\\)\".*/\\1/p" | head -n 1; }

if [ "$hook" = 1 ]; then
  input=$(cat)
  transcript=$(field agent_transcript_path)
  [ -n "$transcript" ] && [ -f "$transcript" ] || exit 0
  dir=$(grep -o '"cwd":"[^"]*"' "$transcript" | tail -n 1 | sed 's/^"cwd":"//; s/"$//')
  project=${CLAUDE_PROJECT_DIR:-$(field cwd)}
  [ -n "$dir" ] && [ -d "$dir" ] || exit 0
  top=$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null) || exit 0
  ptop=$(git -C "$project" rev-parse --show-toplevel 2>/dev/null)
  [ "$top" = "$ptop" ] && exit 0
else
  top=$(git rev-parse --show-toplevel 2>/dev/null) || skip "not inside a git work tree"
fi
cd "$top" || skip "cannot enter $top"

facts=docs/agents/project.md
[ -f "$facts" ] || skip "no $facts here, so there is no gate. The operator writes it with /droid-stack:setup-droid-stack"
command_for() { sed -n "s/^- $1[^:]*:[^\`]*\`\([^\`]*\)\`.*/\1/p" "$facts" | head -n 1; }
cmd=$(command_for "Gate")
[ -n "$cmd" ] && [ "$cmd" != "none" ] || cmd=$(command_for "Test, full suite")
[ -n "$cmd" ] && [ "$cmd" != "none" ] || skip "no Gate or full-suite command in $facts"

untracked() { git ls-files --others --exclude-standard -z -- . ':(exclude).audit'; }

if [ "$hook" = 1 ]; then
  trunk=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null)
  for b in "$trunk" main master; do
    [ -n "$b" ] && git rev-parse --verify --quiet "$b^{commit}" >/dev/null && { trunk=$b; break; }
  done
  if [ -n "$trunk" ] && mb=$(git merge-base "$trunk" HEAD 2>/dev/null); then
    git diff --quiet "$mb" -- && [ -z "$(untracked)" ] && exit 0
  fi
fi

state=$(git rev-parse --absolute-git-dir)/droid-stack
mkdir -p "$state" || skip "cannot write $state"
scratch=$(mktemp -d) || skip "mktemp failed"
trap 'rm -rf "$scratch"' EXIT
index=$(git rev-parse --git-path index)
[ -f "$index" ] && cp "$index" "$scratch/index"
key=$(GIT_INDEX_FILE="$scratch/index" git add -A -- . ':(exclude).audit' >/dev/null 2>&1 &&
  GIT_INDEX_FILE="$scratch/index" git write-tree 2>/dev/null)
[ -n "$key" ] || skip "cannot hash the tree state"

if [ "$(cat "$state/gate-pass" 2>/dev/null)" = "$key" ]; then
  [ "$hook" = 1 ] || say "already passed at this tree state"
  exit 0
fi
[ "$hook" = 1 ] && [ "$(cat "$state/gate-fail" 2>/dev/null)" = "$key" ] && exit 0

sh -c "$cmd" </dev/null >"$state/gate.log" 2>&1
status=$?
if [ "$status" = 0 ]; then
  printf '%s\n' "$key" >"$state/gate-pass"
  [ "$hook" = 1 ] || say "pass: $cmd"
  exit 0
fi
printf '%s\n' "$key" >"$state/gate-fail"
{
  printf 'gate: FAIL (exit %s) in %s: %s\n' "$status" "$top" "$cmd"
  tail -n 60 "$state/gate.log"
  printf 'gate: full output in %s\n' "$state/gate.log"
  [ "$hook" = 1 ] && printf 'gate: fix the cause and finish again. If the base already fails the same way, say so in your report and finish.\n'
} >&2
[ "$hook" = 1 ] && exit 2
exit 1
