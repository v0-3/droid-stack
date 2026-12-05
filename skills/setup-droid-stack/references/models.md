# Models, per user

Step 4 of `/droid-stack:setup-droid-stack`. It writes `~/.claude/rules/pstack-models.md`, which sets the model and effort for each pstack role. Claude Code loads every `.md` file in `~/.claude/rules/` into each new session, so the role lines are in context without a read.

A value is `<model> <effort>`, such as `opus xhigh`, or one of the aliases `inherit-parent` and `auto`. Both aliases mean that the role runs on the parent chat's model.

## Steps

### 1. Detect available models

The available models are the `model` values that the `Agent` tool schema lists in this session. The available efforts are its `effort` values. If you cannot read the schema, ask the user which models they have. Never write a model you have not confirmed. The aliases are always valid.

### 2. Load current state

The default mapping is the file shape in step 5. If `~/.claude/rules/pstack-models.md` exists, read it and treat its `# budget` line and its role values as the current choices. Otherwise start from the defaults. A line whose role is not in step 5, such as `hardest tasks` or `architect runners`, is from a retired role. Drop it and tell the user.

### 3. Budget, map, and confirm

**(a) Ask for a budget.** Use AskUserQuestion. Offer these three options, and name the current budget when the file records one. With no file, say that `large` matches the skill defaults.

- `large`: xhigh reasoning
- `medium`: high reasoning
- `small`: medium reasoning

**(b) Apply it.** Build the working table from the defaults, and on a re-run keep any role the user changed by model, list, or alias. Each role has a target effort, which is its default's effort moved by the budget. `large` keeps it, `medium` lowers it one step, and `small` lowers it two steps, on the ladder `xhigh` > `high` > `medium` > `low`. No role runs above `xhigh`, and a target at the bottom of the ladder stays there. Set the effort of every real entry in the role, panel entries included, to the role's target. The effort is the last token. If the schema does not list the target effort, use the highest listed effort below it. The aliases do not change. So `medium` turns `opus xhigh` into `opus high` and `opus high` into `opus medium`. The budget lowers the effort a code-writing delegate takes from its ticket's tier by the same steps, per the Subagents section of the **droid-mode** skill.

**(c) Show the roles and confirm.** Show every role with its value, and mark any model that step 1 did not detect as needing a choice. List each line that step 2 dropped. Ask whether to accept as shown or change specific roles, and offer the detected models at `xhigh` or below plus the two aliases. Use AskUserQuestion.

- `arena runners` and `interrogate reviewers` are lists. One subagent runs per entry, alias entries included, so the list length sets the count.
- `arena cross-judge pool` is a list, but Arena runs one judge. It takes the first entry that names a model other than the parent's, so order the list by preference. An alias entry never judges.
- `swarm workers` is the model for every worker unless a race assigns another model per arm.

### 4. Validate

Every real model written must be one that step 1 detected, at `xhigh` or below. The aliases always pass. If a chosen model is not available, stop and ask again.

### 5. Write the file

Write `~/.claude/rules/pstack-models.md` with no frontmatter: the two comment lines, the `# defaults: 3` line, a `# budget` line with the chosen label and the effort that label names, and one line per role. Overwrite the whole file so re-runs give the same result. Never put the role lines in `CLAUDE.md` or `AGENTS.md`. Shape:

```
# pstack model configuration. One line per role, as `<model> <effort>`. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` as a value: the role runs on the parent chat model (omit Agent `model`). Alias entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: large (xhigh)
feature, refactoring: opus xhigh
bug-fix: opus xhigh
perf-issue: opus xhigh
hillclimb: opus xhigh
judgment and prose: opus xhigh
arena runners: fable high, opus high, inherit-parent
arena cross-judge pool: opus high, fable high
swarm workers: opus high
interrogate reviewers: fable high, opus high, inherit-parent
```

### 6. Confirm

Tell the user the file was written and that it applies to new sessions. Re-running `/droid-stack:setup-droid-stack` updates it.
