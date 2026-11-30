#!/bin/sh
# Read-only state check for team-stack. Run from the project root.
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
for n in poteto-mode tdd deslop control-ui control-cli no-comments interrogate architect unslop \
  grill-with-docs domain-modeling to-spec to-tickets principle-test-by-risk-tier create-verification-skill; do
  [ -f "$SKILLS/$n/SKILL.md" ] || say missing "skill:$n" "reinstall team-stack"
done
for f in skills/poteto-mode/playbooks/feature.md skills/poteto-mode/playbooks/bug-fix.md \
  skills/poteto-mode/playbooks/refactoring.md skills/poteto-mode/playbooks/opening-a-pr.md \
  skills/poteto-mode/playbooks/qa-handoff.md agents/poteto-agent.md agents/comment-sicko.md \
  docs/harness/claude-code.md; do
  [ -f "$ROOT/$f" ] || say missing "file:$f" "reinstall team-stack"
done

# 2. Other copies of the same skills. Two copies give contradictory instructions.
for base in "$HOME_DIR/.cursor/plugins" "$HOME_DIR/.claude/plugins" "$HOME_DIR/.cursor/skills" \
  "$HOME_DIR/.claude/skills" "$HOME_DIR/.agents/skills" .cursor/skills .claude/skills .agents/skills; do
  [ -d "$base" ] || continue
  find "$base" -type f \( -path '*/poteto-mode/SKILL.md' -o -path '*/to-tickets/SKILL.md' \
    -o -path '*/setup-pstack/SKILL.md' -o -path '*/setup-matt-pocock-skills/SKILL.md' \) 2>/dev/null |
  while IFS= read -r p; do
    real=$(cd "$(dirname "$p")" && pwd -P)
    case "$real" in "$ROOT"/*) continue ;; esac
    proot=$(cd "$real/../.." && pwd -P)
    grep -qs '"name"[[:space:]]*:[[:space:]]*"team-stack"' "$proot/.claude-plugin/plugin.json" \
      "$proot/.cursor-plugin/plugin.json" "$proot/plugin.json" && continue
    say manual duplicate "$p"
  done
done

# 3. Project.
if top=$(git rev-parse --show-toplevel 2>/dev/null); then
  say ok git "$top"
  url=$(git remote get-url origin 2>/dev/null)
  case "$url" in
    *github.com*) say hint tracker "github ($url)" ;;
    *gitlab*) say hint tracker "gitlab ($url)" ;;
    "") say hint tracker "local (no git remote)" ;;
    *) say hint tracker "other ($url)" ;;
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
  *) say ok instructions "Agent skills block in$block (import=$imports)" ;;
esac

for f in docs/agents/triage-labels.md docs/agents/domain.md CONTEXT.md CONTEXT-MAP.md; do
  [ -f "$f" ] && say differs "$f" "left by an earlier setup. See references/project-files.md"
done
[ -f GLOSSARY.md ] || [ -f GLOSSARY-MAP.md ] && say ok glossary present || say hint glossary "none yet. domain-modeling creates it when the first term resolves"
[ -d docs/adr ] && say ok adr present || say hint adr "none yet. Created with the first ADR"

# 4. Tracker tools and labels.
type=$(sed -n 's/^- Type:[[:space:]]*\([a-z]*\).*/\1/p' "$P" 2>/dev/null | head -n 1)
labels=$(awk -F'|' '/^\| *(ready-for-agent|ready-for-qa|tier:[a-z]+) *\|/ { gsub(/[` ]/, "", $3); if ($3 != "") print $3 }' "$P" 2>/dev/null)
case "$type" in
  github|gitlab)
    cli=gh; [ "$type" = gitlab ] && cli=glab
    if command -v "$cli" >/dev/null 2>&1; then
      if "$cli" auth status >/dev/null 2>&1; then
        say ok "$cli" "installed and signed in"
        if [ "$cli" = gh ]; then have=$(gh label list --limit 300 --json name --jq '.[].name' 2>/dev/null)
        else have=$(glab label list 2>/dev/null); fi
        for l in $labels; do
          printf '%s\n' "$have" | grep -Fq -- "$l" && say ok "label:$l" present || say missing "label:$l" "create it. See references/project-files.md"
        done
      else
        say manual "$cli" "installed but not signed in. Run: $cli auth login"
      fi
    else
      say manual "$cli" "not installed. The $type tracker needs it"
    fi ;;
  local) [ -d .scratch ] && say ok .scratch present || say hint .scratch "created by the first spec or ticket" ;;
esac

# 5. Per-user model rule.
found=no
for f in "$HOME_DIR/.cursor/rules/pstack-models.mdc" "$HOME_DIR/.claude/rules/pstack-models.md"; do
  [ -f "$f" ] || continue
  found=yes
  grep -q '^# defaults: 3' "$f" && say ok models "$f" || say differs models "$f is from an older setup. Step 4"
done
[ "$found" = no ] && say missing models "no model rule for this user. Step 4"

# 6. Verification skill.
v=$(ls -d .cursor/skills/verify-* .claude/skills/verify-* .agents/skills/verify-* 2>/dev/null | head -n 1)
[ -n "$v" ] && say ok verify-skill "$v" || say hint verify-skill "none. Step 5"

# 7. Stack hints for step 2.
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
