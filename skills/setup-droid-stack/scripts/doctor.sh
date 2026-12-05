#!/bin/sh
# Read-only state check for droid-stack. Run from the project root.
# Prints one line per item: <state> TAB <item> TAB <detail>
# States: ok, missing, differs, hint, manual. Exit code is always 0.

SKILL_DIR=$(cd "$(dirname "$0")/.." && pwd -P)
SKILLS=$(dirname "$SKILL_DIR")
ROOT=$(dirname "$SKILLS")
HOME_DIR=${HOME:-/nonexistent}

say() { printf '%s\t%s\t%s\n' "$1" "$2" "$3"; }

# 1. The skillset itself.
total=0; bad=""
for d in "$SKILLS"/*/; do
  n=$(basename "$d")
  [ -f "$d/SKILL.md" ] || continue
  total=$((total + 1))
  grep -Eq "^name:[[:space:]]*[\"']?$n[\"']?[[:space:]]*\$" "$d/SKILL.md" || bad="$bad $n"
done
[ -z "$bad" ] && say ok skills "$total skills with valid names in $SKILLS" || say differs skills "name does not match folder:$bad"
for n in droid-mode tdd deslop control-ui control-cli no-comments interrogate architect unslop \
  grill-with-docs domain-modeling to-spec to-tickets principle-test-by-risk-tier create-verification-skill test-review qa-run; do
  [ -f "$SKILLS/$n/SKILL.md" ] || say missing "skill:$n" "reinstall droid-stack"
done
for f in skills/droid-mode/playbooks/feature.md skills/droid-mode/playbooks/bug-fix.md \
  skills/droid-mode/playbooks/refactoring.md skills/droid-mode/playbooks/opening-a-pr.md \
  skills/droid-mode/playbooks/qa-handoff.md skills/droid-mode/playbooks/ticket-queue.md \
  skills/droid-mode/references/gitlab.md skills/droid-mode/scripts/gate.sh \
  skills/no-comments/scripts/comment-scan.sh skills/qa-run/scripts/acceptance.sh hooks/hooks.json \
  agents/droid-agent.md agents/comment-sicko.md agents/test-engineer.md agents/qa-tester.md; do
  [ -f "$ROOT/$f" ] || say missing "file:$f" "reinstall droid-stack"
done

# 2. Other copies of the same skills. Two copies give contradictory instructions.
copies() {
  find "$1" -type f \( -path '*/poteto-mode/SKILL.md' -o -path '*/to-tickets/SKILL.md' \
    -o -path '*/setup-pstack/SKILL.md' -o -path '*/setup-matt-pocock-skills/SKILL.md' \) 2>/dev/null
}
# A skill that demands a failing test first for every change overrides the testing tiers.
conflicts() { find "$1" -type f -path '*/test-driven-development/SKILL.md' 2>/dev/null; }
TIERS="its test-driven-development skill requires a failing test first in every tier, which overrides droid-stack's testing tiers"
is_droid_stack() { grep -qs '"name"[[:space:]]*:[[:space:]]*"droid-stack"' "$1/.claude-plugin/plugin.json"; }

# Plugins count only when installed and enabled. ~/.claude/plugins also keeps old cached versions
# and marketplace catalogs, which Claude Code does not load.
TAB=$(printf '\t')
if plugins=$(claude plugin list --json 2>/dev/null); then
  printf '%s\n' "$plugins" | tr '{},' '\n\n\n' | awk '
    function val(s) { sub(/^[^:]*:[[:space:]]*"?/, "", s); sub(/"?[[:space:]]*$/, "", s); return s }
    function emit() { if (on == "true" && path != "") print id "\t" path; id = on = path = "" }
    /"id"[[:space:]]*:/ { emit(); id = val($0) }
    /"enabled"[[:space:]]*:/ { on = val($0) }
    /"installPath"[[:space:]]*:/ { path = val($0) }
    END { emit() }' |
  while IFS="$TAB" read -r id path; do
    is_droid_stack "$path" && continue
    [ -n "$(copies "$path" | head -n 1)" ] && say manual duplicate "plugin $id at $path"
    [ -n "$(conflicts "$path" | head -n 1)" ] && say manual conflict "plugin $id at $path: $TIERS"
  done
else
  say manual plugins "claude plugin list --json failed, so other copies of pstack or mattpocock-skills were not checked. Run it and fix what it reports"
fi
for base in "$HOME_DIR/.claude/skills" .claude/skills; do
  [ -d "$base" ] || continue
  copies "$base" | while IFS= read -r p; do
    real=$(cd "$(dirname "$p")" && pwd -P)
    case "$real" in "$ROOT"/*) continue ;; esac
    is_droid_stack "$(cd "$real/../.." && pwd -P)" && continue
    say manual duplicate "$p"
  done
  conflicts "$base" | while IFS= read -r p; do say manual conflict "$(dirname "$p"): $TIERS"; done
done

# 3. Project.
if top=$(git rev-parse --show-toplevel 2>/dev/null); then
  say ok git "$top"
  url=$(git remote get-url origin 2>/dev/null)
  case "$url" in
    *github.com*) say hint host "github ($url). Tracker: github unless tickets live elsewhere" ;;
    *gitlab*) say hint host "gitlab ($url). Tracker: gitlab unless tickets live elsewhere" ;;
    "") say hint host "none (no git remote). Tracker: local" ;;
    *) say hint host "other ($url)" ;;
  esac
else
  say manual git "not a git repository. Run setup from the project root"
fi

P=docs/agents/project.md
if [ -f "$P" ]; then
  if grep -q '<\.\.\.>\|<glob or area>' "$P"; then say differs "$P" "placeholders left"; else say ok "$P" "present"; fi
else
  say missing "$P" "step 3"
fi
[ -f docs/agents/issue-tracker.md ] && say ok docs/agents/issue-tracker.md present || say missing docs/agents/issue-tracker.md "step 3"
if [ -n "$top" ]; then
  git check-ignore -q --no-index .audit/probe && say ok .gitignore ".audit/ is ignored" ||
    say missing .gitignore ".audit/ is not ignored. Step 3"
fi

block=""
for f in AGENTS.md CLAUDE.md; do
  [ -f "$f" ] || continue
  if grep -q '^## Agent skills' "$f"; then
    block="$block $f"
    grep -q 'docs/agents/project.md' "$f" || say differs "$f" "Agent skills block is from an older setup"
  fi
done
has_agents=no; has_claude=no
[ -f AGENTS.md ] && has_agents=yes
[ -f CLAUDE.md ] && has_claude=yes
imports=no
[ "$has_claude" = yes ] && grep -q '^@AGENTS.md' CLAUDE.md && imports=yes
case "$block" in
  "") say missing instructions "no Agent skills block (AGENTS.md=$has_agents CLAUDE.md=$has_claude import=$imports)" ;;
  *" "*" "*) say differs instructions "Agent skills block appears in both files:$block" ;;
  " AGENTS.md")
    if [ "$imports" = yes ]; then say ok instructions "Agent skills block in AGENTS.md, imported by CLAUDE.md"
    else say differs instructions "Agent skills block is in AGENTS.md, but no CLAUDE.md imports it with @AGENTS.md"; fi ;;
  *) say ok instructions "Agent skills block in$block" ;;
esac

for f in docs/agents/triage-labels.md docs/agents/domain.md CONTEXT.md CONTEXT-MAP.md; do
  [ -f "$f" ] && say differs "$f" "left by an earlier setup. See references/project-files.md"
done
[ -f GLOSSARY.md ] || [ -f GLOSSARY-MAP.md ] && say ok glossary present || say hint glossary "none yet. domain-modeling creates it when the first term resolves"
[ -d docs/adr ] && say ok adr present || say hint adr "none yet. Created with the first ADR"

# 4. Code host and tracker tools, and tracker labels.
host=$(sed -n 's/^- Host:[[:space:]]*\([a-z]*\).*/\1/p' "$P" 2>/dev/null | head -n 1)
type=$(sed -n 's/^- Type:[[:space:]]*\([a-z]*\).*/\1/p' "$P" 2>/dev/null | head -n 1)
labels=$(awk -F'|' '/^\| *(ready-for-agent|ready-for-qa|tier:[a-z]+) *\|/ { gsub(/[` ]/, "", $3); if ($3 != "") print $3 }' "$P" 2>/dev/null)
[ -f "$P" ] && [ -z "$host" ] && say differs "$P" "no Code host line. Step 3"
for line in "Gate, before a push" "Acceptance checks" "Automated QA runs on" "Automated QA signs off"; do
  [ -f "$P" ] && ! grep -q "^- $line:" "$P" && say differs "$P" "no '$line' line, from an older setup. Step 2"
done
signed=""
for t in "$host" "$type"; do
  case "$t" in github) cli=gh ;; gitlab) cli=glab ;; *) continue ;; esac
  case " $seen " in *" $cli "*) continue ;; esac
  seen="$seen $cli"
  if ! command -v "$cli" >/dev/null 2>&1; then
    say manual "$cli" "not installed. This project's $t setting needs it"
  elif "$cli" auth status >/dev/null 2>&1; then
    say ok "$cli" "installed and signed in"; signed="$signed $cli"
  else
    say manual "$cli" "installed but not signed in. Run: $cli auth login"
  fi
done
if [ "$host" = github ]; then
  command -v bun >/dev/null 2>&1 && say ok bun installed ||
    say manual bun "not installed. The Babysit and Shipping playbooks watch pull requests with it"
fi
case "$type" in
  github|gitlab)
    cli=gh; [ "$type" = gitlab ] && cli=glab
    case " $signed " in *" $cli "*)
      if [ "$cli" = gh ]; then have=$(gh label list --limit 300 --json name --jq '.[].name' 2>/dev/null)
      else have=$(glab label list 2>/dev/null); fi
      for l in $labels; do
        printf '%s\n' "$have" | grep -Fq -- "$l" && say ok "label:$l" present || say missing "label:$l" "create it. See references/project-files.md"
      done ;;
    esac ;;
  local) [ -d .scratch ] && say ok .scratch present || say hint .scratch "created by the first spec or ticket" ;;
esac

# 5. Per-user model rule.
found=no
for f in "$HOME_DIR/.claude/rules/pstack-models.md"; do
  [ -f "$f" ] || continue
  found=yes
  grep -q '^# defaults: 3' "$f" && say ok models "$f" || say differs models "$f is from an older setup. Step 4"
done
[ "$found" = no ] && say missing models "no model rule for this user. Step 4"

# 6. Verification skill.
v=$(ls -d .claude/skills/verify-* 2>/dev/null | head -n 1)
[ -n "$v" ] && say ok verify-skill "$v" || say hint verify-skill "none. Step 5"

# 7. CI job.
if [ -f .github/workflows/droid-stack.yml ] || grep -qs '^droid-stack:' .gitlab-ci.yml; then
  for s in test-review/scripts/bar-guard.sh qa-run/scripts/acceptance.sh; do
    copy=.droid-stack/${s##*/}
    if cmp -s "$SKILLS/$s" "$copy"; then say ok "$copy" "matches the plugin"
    else say differs "$copy" "missing or older than the plugin's copy. See references/project-files.md"; fi
  done
else
  say hint ci-job "none. Step 6"
fi

# 8. Stack hints for step 2.
[ -f pnpm-lock.yaml ] && say hint stack "pnpm"
[ -f yarn.lock ] && say hint stack "yarn"
[ -f package-lock.json ] && say hint stack "npm"
[ -f bun.lock ] || [ -f bun.lockb ] && say hint stack "bun"
if [ -f package.json ]; then
  for s in test typecheck lint dev start; do
    grep -Eq "\"$s\"[[:space:]]*:" package.json && say hint script "package.json has \"$s\""
  done
fi
[ -f tsconfig.json ] && say hint stack "typescript"
[ -f pyproject.toml ] || [ -f pytest.ini ] || [ -f setup.cfg ] && say hint stack "python"
[ -f go.mod ] && say hint stack "go (go test ./...)"
[ -f Cargo.toml ] && say hint stack "rust (cargo test)"
[ -f Gemfile ] && say hint stack "ruby"
[ -f pom.xml ] || [ -f build.gradle ] || [ -f build.gradle.kts ] && say hint stack "jvm"
[ -f Makefile ] && grep -q '^test:' Makefile && say hint script "Makefile has a test target"
[ -d .github/workflows ] && say hint ci ".github/workflows"
[ -f .gitlab-ci.yml ] && say hint ci ".gitlab-ci.yml"
exit 0
