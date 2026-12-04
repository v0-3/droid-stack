#!/usr/bin/env bash
# List the ways a change lowers the test bar. Read-only.
#
#   bar-guard.sh [base]         the branch from its merge base with base (default main) through the working tree
#   bar-guard.sh <base> <head>  commits only, from the merge base of base and head to head
#
# One line per hit: <kind> <file[:line]> <text>. Kinds:
#   skip           a test skipped, focused, or marked expected to fail
#   suppression    a lint, type, or coverage check silenced
#   deleted-test   a test file deleted
#   assertions     a test file lost more assertion lines than it gained
#   threshold      a coverage threshold line changed in a config file
# Markdown and text files are not scanned.
# Exit 0 when clean, 1 with hits, 2 when the diff cannot be read.
set -u

die() { printf 'bar-guard: %s\n' "$1" >&2; exit 2; }

top=$(git rev-parse --show-toplevel 2>/dev/null) || die "not inside a git work tree"
cd "$top" || die "cannot enter $top"

base=${1:-main}
head=${2:-}
git rev-parse --verify --quiet "$base^{commit}" >/dev/null || die "base $base is not a commit"
if [ -n "$head" ]; then
  git rev-parse --verify --quiet "$head^{commit}" >/dev/null || die "head $head is not a commit"
  mb=$(git merge-base "$base" "$head") || die "$base and $head share no merge base"
  range="${mb:0:12}..$head"
else
  mb=$(git merge-base "$base" HEAD) || die "$base and HEAD share no merge base"
  range="${mb:0:12}..working tree"
fi

tmp=$(mktemp) || die "mktemp failed"
trap 'rm -f "$tmp"' EXIT

if [ -n "$head" ]; then
  git diff --no-color --no-ext-diff -U0 "$mb" "$head" >"$tmp" || die "git diff failed"
else
  git diff --no-color --no-ext-diff -U0 "$mb" >"$tmp" || die "git diff failed"
  while IFS= read -r -d '' f; do
    git diff --no-color --no-ext-diff --no-index -U0 -- /dev/null "$f" >>"$tmp"
    [ $? -le 1 ] || die "git diff failed on untracked $f"
  done < <(git ls-files --others --exclude-standard -z)
fi

awk -v range="$range" '
function trim(s) { sub(/^[[:space:]]+/, "", s); sub(/[[:space:]]+$/, "", s); return s }
function hit(kind, where, text) {
  text = trim(text)
  if (text == "") printf "%-13s %s\n", kind, where
  else printf "%-13s %s  %s\n", kind, where, text
  n++
}
function is_doc(p) { return p ~ /\.(md|mdx|markdown|rst|txt|adoc)$/ }
function is_test(p) {
  return p ~ /(^|\/)(test|tests|__tests__|spec|specs)\// || p ~ /\.(test|spec)\.[A-Za-z]+$/ ||
    p ~ /_(test|spec)\.[A-Za-z]+$/ || p ~ /(^|\/)test_[^\/]*\.py$/ || p ~ /Tests?\.(java|kt|cs|swift)$/
}
function is_config(p) {
  return p ~ /(^|\/)(\.nycrc(\.json|\.ya?ml)?|\.c8rc(\.json)?|\.coveragerc|pyproject\.toml|setup\.cfg|tox\.ini|pytest\.ini|codecov\.ya?ml|package\.json|pom\.xml|build\.gradle(\.kts)?)$/ ||
    p ~ /(^|\/)(jest|vitest|vite|karma|nyc|c8)\.config\.[A-Za-z]+$/
}
function is_skip(t) {
  return t ~ /(^|[^A-Za-z0-9_.])(it|test|describe|context|suite)\.(skip|only|todo|fixme)(If)?([^A-Za-z0-9_]|$)/ ||
    t ~ /(^|[^A-Za-z0-9_])(xit|xtest|xdescribe|xcontext|fit|fdescribe|fcontext)[[:space:]]*\(/ ||
    t ~ /@pytest\.mark\.(skip|skipif|xfail)/ || t ~ /@unittest\.(skip|skipIf|skipUnless|expectedFailure)/ ||
    t ~ /pytest\.skip\(|\.skipTest\(/ || t ~ /(^|[^A-Za-z0-9_])t\.Skip(f|Now)?\(/ ||
    t ~ /@(Disabled|Ignore)([^A-Za-z0-9_]|$)/ || t ~ /#\[ignore/ || t ~ /\[Ignore[]("]/ ||
    t ~ /Skip[[:space:]]*=[[:space:]]*"/ || t ~ /markTestSkipped|markTestIncomplete|XCTSkip/
}
function is_suppression(t) {
  return t ~ /@ts-ignore|@ts-expect-error|@ts-nocheck|eslint-disable|biome-ignore|oxlint-disable|tslint:disable/ ||
    t ~ /#[[:space:]]*(type:[[:space:]]*ignore|noqa|pyright:[[:space:]]*ignore|mypy:[[:space:]]*ignore|pylint:[[:space:]]*disable)/ ||
    t ~ /\/\/[[:space:]]*(nolint|lint:ignore)/ || t ~ /#!?\[allow\(/ || t ~ /@SuppressWarnings|@Suppress\(/ ||
    t ~ /rubocop:disable|swiftlint:disable|NOSONAR|phpcs:ignore|@phpstan-ignore|@psalm-suppress/ ||
    t ~ /istanbul ignore|c8 ignore|v8 ignore|pragma:[[:space:]]*no cover|LCOV_EXCL/ || t ~ /--no-verify/
}
function is_assertion(t) {
  return t ~ /(^|[^A-Za-z0-9_])(expect|assert[A-Za-z_]*|should|XCTAssert[A-Za-z]*|require\.[A-Za-z]+|t\.(Errorf?|Fatalf?|Fail))([[:space:]]*[(.!]|[[:space:]])/
}
function is_threshold(t) {
  return t ~ /(threshold|fail_under|fail-under|cov-fail-under|min_coverage|minimum_coverage|branches|functions|lines|statements)"?[[:space:]:=]*[0-9]/
}
/^diff --git / { header = 1; old = ""; new = ""; next }
header && /^--- / { old = substr($0, 5); sub(/^a\//, "", old); next }
header && /^\+\+\+ / {
  new = substr($0, 5); sub(/^b\//, "", new)
  if (new == "/dev/null") { new = ""; if (is_test(old)) hit("deleted-test", old, "") }
  next
}
/^@@/ { header = 0; s = $0; sub(/^@@ -[0-9,]+ \+/, "", s); sub(/[^0-9].*$/, "", s); line = s + 0; next }
header { next }
/^\+/ {
  t = substr($0, 2)
  if (new != "" && !is_doc(new)) {
    if (is_skip(t)) hit("skip", new ":" line, t)
    if (is_suppression(t)) hit("suppression", new ":" line, t)
    if (is_test(new) && is_assertion(t)) added[new]++
    if (is_config(new) && is_threshold(t)) hit("threshold", new ":" line, "+ " t)
  }
  line++
  next
}
/^-/ {
  t = substr($0, 2)
  if (new != "" && !is_doc(new)) {
    if (is_test(new) && is_assertion(t)) removed[new]++
    if (is_config(new) && is_threshold(t)) hit("threshold", new, "- " t)
  }
  next
}
/^ / { line++ }
END {
  for (f in removed) if (removed[f] > added[f]) hit("assertions", f, "removed " removed[f] ", added " (added[f] + 0))
  if (n) printf "bar-guard: %d hits in %s\n", n, range
  else printf "bar-guard: clean, %s\n", range
  exit n ? 1 : 0
}' "$tmp"
