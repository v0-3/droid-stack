#!/usr/bin/env bash
# List the comment lines a change adds, so the no-comments review starts only when there are some. Read-only.
#
#   comment-scan.sh [base]         the branch from its merge base with base (default main) through the working tree
#   comment-scan.sh <base> <head>  commits only, from the merge base of base and head to head
#
# One line per hit: <file>:<line>  <text>. A hit is a whole-line comment, a trailing comment, or a line
# inside an added block comment. Markdown, text, and data files are not scanned. Docstrings are not
# detected, and neither are suppressions that are not comments, such as Rust's #[allow], which bar-guard lists.
# Exit 0 when the change adds no comment, 1 with hits, 2 when the diff cannot be read.
set -u

die() { printf 'comment-scan: %s\n' "$1" >&2; exit 2; }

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
function hit(where, text) { printf "%s  %s\n", where, trim(text); n++ }
function kind(p,   b) {
  b = p; sub(/^.*\//, "", b)
  if (b ~ /^(Dockerfile|Containerfile|Makefile|GNUmakefile|CMakeLists\.txt)$/ || b ~ /^Dockerfile\./) return "hash"
  if (p ~ /\.(js|jsx|mjs|cjs|ts|tsx|mts|cts|java|kt|kts|scala|groovy|gradle|go|rs|c|h|cc|cpp|cxx|hh|hpp|cs|fs|swift|dart|css|scss|sass|less|proto|zig|sol|v)$/) return "slash"
  if (p ~ /\.php$/) return "php"
  if (p ~ /\.(py|pyi|rb|rake|sh|bash|zsh|fish|pl|pm|r|R|jl|ex|exs|cr|nim|tf|tfvars|hcl|ps1|psm1|ya?ml|toml|ini|cfg|conf|cmake|mk|nix|coffee|graphql|gql|dockerignore|gitignore|editorconfig)$/) return "hash"
  if (p ~ /\.(sql|lua|hs|elm|ada|adb|ads)$/) return "dash"
  if (p ~ /\.(html|htm|xml|xhtml|svg|vue|svelte|astro|xaml|csproj|fsproj|vbproj|props|targets|resx|plist)$/) return "markup"
  if (p ~ /\.(razor|cshtml)$/) return "razor"
  return ""
}
function unquote(t) {
  gsub(/"([^"\\]|\\.)*"/, "\"\"", t)
  gsub(/'"'"'([^'"'"'\\]|\\.)*'"'"'/, "'"'"''"'"'", t)
  gsub(/`([^`\\]|\\.)*`/, "``", t)
  return t
}
function opens(t, opener, closer,   i, rest) {
  i = index(t, opener); if (!i) return 0
  rest = substr(t, i + length(opener))
  return index(rest, closer) == 0
}
function closes(t, closer) { return index(t, closer) > 0 }
function is_comment(t, k,   s, u) {
  s = trim(t)
  if (s == "") return 0
  u = " " unquote(t)
  if (k == "slash" || k == "php" || k == "razor") {
    if (s ~ /^(\/\/|\/\*)/) return 1
    if (u ~ /[[:space:];{}(),]\/\/|[[:space:];{}(),]\/\*/) return 1
  }
  if (k == "hash" || k == "php") {
    if (s ~ /^#/ && s !~ /^#!/) return 1
    if (u ~ /[[:space:]]#([[:space:]]|$)/) return 1
  }
  if (k == "dash") {
    if (s ~ /^(--|\/\*)/) return 1
    if (u ~ /[[:space:]]--([[:space:]]|$)/) return 1
  }
  if (k == "markup" || k == "razor") {
    if (index(u, "<!--")) return 1
  }
  if (k == "razor" && index(u, "@*")) return 1
  return 0
}
/^diff --git / { header = 1; file = ""; k = ""; block = ""; next }
header && /^\+\+\+ / {
  file = substr($0, 5); sub(/^b\//, "", file)
  if (file == "/dev/null") file = ""
  k = file == "" ? "" : kind(file)
  next
}
/^@@/ { header = 0; block = ""; s = $0; sub(/^@@ -[0-9,]+ \+/, "", s); sub(/[^0-9].*$/, "", s); line = s + 0; next }
header { next }
/^\+/ {
  t = substr($0, 2)
  if (k != "") {
    u = unquote(t)
    if (block != "") {
      hit(file ":" line, t)
      if (closes(u, block)) block = ""
    } else if (is_comment(t, k)) {
      hit(file ":" line, t)
      if ((k == "slash" || k == "php" || k == "dash" || k == "razor") && opens(u, "/*", "*/")) block = "*/"
      else if ((k == "markup" || k == "razor") && opens(u, "<!--", "-->")) block = "-->"
      else if (k == "razor" && opens(u, "@*", "*@")) block = "*@"
    }
  }
  line++
  next
}
/^-/ { next }
/^ / { line++ }
END {
  if (n) printf "comment-scan: %d added comment lines in %s\n", n, range
  else printf "comment-scan: no added comments, %s\n", range
  exit n ? 1 : 0
}' "$tmp"
