---
name: setup-droid-stack
description: Configures which Claude model and effort droid-stack uses per role, at a chosen reasoning budget, and writes them to ~/.claude/rules/droid-stack-models.md. Use for /droid-stack:setup-droid-stack, "configure droid-stack models", "droid-stack budget", or changing droid-stack's model choices.
disable-model-invocation: true
---

# Setup droid-stack

Write `~/.claude/rules/droid-stack-models.md`. Claude Code loads every `.md` file in `~/.claude/rules/` into each new session, so its role lines are in context wherever droid-stack runs.

## Steps

### 1. Detect available models

The detected models are the `model` values the `Agent` tool schema lists in this session (`opus`, `sonnet`, `haiku`, `fable`), and the detected efforts are its `effort` values. Write each real choice as `<model> <effort>`, such as `opus xhigh`. The names are aliases, because the `Agent` tool takes no version numbers. `opus` runs Opus 5.6, unless the chat itself runs an older Opus, which its `opus` subagents then share. If the schema lists no `model` values, ask the user which of the four they can use. Never write a model you have not confirmed. The aliases `inherit-parent` and `auto` are always valid. Both mean the role runs on the parent chat model.

### 2. Load current state

If `~/.claude/rules/droid-stack-models.md` exists, read it. Treat its `# budget` line and its role values as the current choices. Drop any line whose role is not in step 5, and list the dropped lines in step 3. A file without the `# defaults: 1` line is not this format, so start from the step 5 defaults and say so. With no file, start from the step 5 defaults.

### 3. Budget, map, and confirm

**(a) Ask for a budget.** Use `AskUserQuestion` when the session has it, otherwise plain text. Offer these three options with these exact labels, and name the current budget when the file records one. With no file, say that `large` matches the skill defaults.

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Apply it.** Build the working table from the step 5 defaults. On a re-run, keep every role whose model, list, or alias the user changed from the default. Each role's target effort is its default effort moved by the budget: `large` keeps it, `medium` lowers it one step, and `small` lowers it two steps, on the ladder `xhigh` > `high` > `medium` > `low`. No role runs above `xhigh`, and a target at the bottom stays there. Set the effort of every real entry in the role, panel entries included, to the role's target. If that effort is not detected, use the highest detected effort below it. `inherit-parent` and `auto` do not change.

**(c) Show the roles and confirm.** Show every role with its value and list each line step 2 dropped. Ask whether to accept as-is or change specific roles. Offer the detected models at `xhigh` or below, plus `inherit-parent` and `auto`. Panel roles (`arena runners`, `interrogate reviewers`) are lists, and one subagent runs per entry, alias entries included, so the list length sets the count. `arena cross-judge pool` is also a list, but arena runs one judge: the first entry whose model family differs from the parent's, so order it by preference. An `inherit-parent` or `auto` entry never judges. `swarm workers` is the default for every worker, mechanical edit, and verification unless a race assigns another model per arm.

### 4. Validate

Every real entry must name a detected model at a detected effort at or below `xhigh`. `inherit-parent` and `auto` always pass. If a chosen entry is not available, ask again.

### 5. Write the rule

Write `~/.claude/rules/droid-stack-models.md` with no frontmatter: the comment lines, the `# defaults: 1` line, a `# budget` line with the chosen label and the effort that label names, and one line per role, with the labels droid-mode uses. Overwrite the whole file so re-runs stay idempotent. Never put the role lines in `CLAUDE.md` or `AGENTS.md`. The defaults:

```
# droid-stack model configuration. One line per role, as `<model> <effort>`. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` as a value: the role runs on the parent chat model (omit the Agent `model`). Alias entries in a panel list still count toward its fan-out.
# defaults: 1
# budget: large (xhigh)
feature, refactoring: opus xhigh
bug-fix: opus xhigh
perf-issue: opus xhigh
hillclimb: opus xhigh
judgment and prose: opus xhigh
arena runners: fable high, opus high, sonnet high
arena cross-judge pool: opus high, sonnet high
swarm workers: sonnet high
interrogate reviewers: fable high, opus high, sonnet high
```

### 6. Confirm

Tell the user the rule was written and applies to new sessions. Re-running this skill updates it. Mention once that `claude plugin configure droid-stack` sets the droid core's `intensity` (`off`, `full`, or `ultra`).

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with /droid-stack:create-verification-skill." On yes, read and follow the [create-verification-skill](../create-verification-skill/SKILL.md) skill. On no, move on without pushing.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code). If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with /droid-stack:create-formal-verification-skill." On yes, read and follow the [create-formal-verification-skill](../create-formal-verification-skill/SKILL.md) skill. On no, move on without pushing.
