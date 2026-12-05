#!/usr/bin/env bash
# Run the project's acceptance checks, one executable file per acceptance criterion, from the repository root.
#
#   acceptance.sh [dir] [ticket]   dir defaults to tests/acceptance. With a ticket, only files named <ticket>-*
#
# A check is named <ticket>-<criterion number>-<slug>, starts what it needs, checks one observable result,
# cleans up, and exits 0 on a pass. Files in subfolders and files that are not executable are helpers, not checks.
# One line per check: pass|fail <file> <seconds>s, with a failing check's output after its line.
# Exit 0 when every check passes, 1 when one fails, 2 when there is no check to run.
set -u

die() { printf 'acceptance: %s\n' "$1" >&2; exit 2; }

top=$(git rev-parse --show-toplevel 2>/dev/null) || die "not inside a git work tree"
cd "$top" || die "cannot enter $top"

dir=${1:-tests/acceptance}
ticket=${2:-}
[ -d "$dir" ] || die "no folder $dir"

out=$(mktemp) || die "mktemp failed"
trap 'rm -f "$out"' EXIT

ran=0; failed=0
for f in "$dir"/*; do
  [ -f "$f" ] && [ -x "$f" ] || continue
  name=${f##*/}
  [ -z "$ticket" ] || case "$name" in "$ticket"-*) ;; *) continue ;; esac
  ran=$((ran + 1))
  start=$(date +%s)
  "./$f" >"$out" 2>&1
  status=$?
  secs=$(( $(date +%s) - start ))
  if [ "$status" = 0 ]; then
    printf 'pass %s %ss\n' "$f" "$secs"
  else
    failed=$((failed + 1))
    printf 'fail %s %ss (exit %s)\n' "$f" "$secs" "$status"
    sed 's/^/    /' "$out"
  fi
done

[ "$ran" -gt 0 ] || die "no executable check in $dir${ticket:+ for ticket $ticket}"
printf 'acceptance: %d of %d checks passed\n' "$((ran - failed))" "$ran"
[ "$failed" = 0 ]
