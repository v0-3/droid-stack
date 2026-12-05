# Project files

Everything here is per project and is committed. Write only what is missing or wrong. For an existing file, show the diff and wait.

## `docs/agents/project.md`

The one place for team inputs. Fill every `<...>` from detection and the user's answers. Leave no placeholder. Write `none` where a command does not exist. The gate is the one command a push must pass, and it includes the full suite, because skills run the gate in place of the suite. When the project has none, join the typecheck, lint, and full-suite commands with `&&`.

```markdown
# Project facts for agents

Written by `/droid-stack:setup-droid-stack`. Edit by hand at any time. Skills read this file and do not ask again.

## Stack
- Languages and frameworks: <...>
- Package manager: <...>

## Commands
- Install: `<...>`
- Test, full suite: `<...>`
- Test, one file: `<...>`
- Typecheck: `<...>`
- Lint: `<...>`
- Run the app: `<...>`
- Gate, before a push: `<...>`

## Critical paths
A change that touches one of these is tier `critical`. One glob or area per line, with the reason.
- `<glob or area>`: <reason>

## Code host
- Host: <github | gitlab>

## Tracker
- Type: <github | gitlab | local | other>
- Operations: `docs/agents/issue-tracker.md`

| Role | Label in this tracker |
|---|---|
| ready-for-agent | `<...>` |
| ready-for-qa | `<...>` |
| tier:critical | `<...>` |
| tier:standard | `<...>` |
| tier:minor | `<...>` |

## Domain docs
- Layout: <single-context | multi-context>

## QA
- Verification skill: <`verify-<app>` | none>
- Acceptance checks: `<folder, default tests/acceptance>`
- Automated QA runs on: <every tier | critical and standard | critical | none>
- Automated QA signs off: <minor and standard | minor | none>
- Testers pick up tickets labeled ready-for-qa.
```

Default the domain layout to single-context, one `GLOSSARY.md` and `docs/adr/` at the root, without asking. Offer multi-context only when the repo has workspace packages that each hold their own source tree.

## `docs/agents/issue-tracker.md`

Copy the seed that matches the tracker type from this folder: [tracker-github.md](tracker-github.md), [tracker-gitlab.md](tracker-gitlab.md), or [tracker-local.md](tracker-local.md). For another tracker, write the file from the user's paragraph and cover the same headings as the GitHub seed.

The code host decides how pull requests are opened: `gh pr` on GitHub, `glab mr` on GitLab. It can differ from the tracker. A GitHub or GitLab tracker needs a reachable repo. When no git remote points at the host, get the URL from the user and add the remote. Done when `gh repo view` or `glab repo view` prints the project.

## `.gitignore`

Add `.audit/` on its own line. Agents keep QA evidence, code briefs, and decision trails there, and none of it belongs in a commit. Create `.gitignore` when the repo has none.

## Labels

For GitHub or GitLab, create each label in the table that the tracker lacks, with `gh label create <name>` or `glab label create --name <name>`. List the existing labels first, and never create a label that the table maps to an existing one.

## CI job

Only on a yes in step 6 of the skill. The job runs the gate, the acceptance checks, and `bar-guard.sh` on every pull request or merge request. A bar-guard hit is a warning, not a failure, because a ticket can change a tested behavior on purpose.

1. Copy `../test-review/scripts/bar-guard.sh` and `../qa-run/scripts/acceptance.sh` from this skill's parent folder into `.droid-stack/` in the project, so CI runs the same scripts the agents run.
2. GitHub: write `.github/workflows/droid-stack.yml` from [ci-github.yml](ci-github.yml). GitLab: add the job in [ci-gitlab.yml](ci-gitlab.yml) to `.gitlab-ci.yml`, shown as a diff when the file exists.
3. Fill every `<...>` from `docs/agents/project.md`. The GitLab image needs the stack's tools, bash, and git. Ask for it when the repo does not name one.

The doctor reports `differs` when a copy in `.droid-stack/` no longer matches the plugin. Copy it again.

## The `## Agent skills` block

Claude Code reads `CLAUDE.md`. Pick the file like this:

- `CLAUDE.md` exists and has no `@AGENTS.md` line: edit `CLAUDE.md`.
- `CLAUDE.md` contains an `@AGENTS.md` line: edit `AGENTS.md`, which the import loads.
- Only `AGENTS.md` exists: ask. Recommend the block in `AGENTS.md` plus a one-line `CLAUDE.md` that contains `@AGENTS.md`.
- Both exist with no import: ask which one the team maintains, and put the block there.
- Neither exists: create `CLAUDE.md`.

Write the block once. If a `## Agent skills` heading exists, replace the content under it and leave the rest of the file alone.

```markdown
## Agent skills

Project facts for agents (stack, commands, critical paths, tracker, labels) are in `docs/agents/project.md`. Read it before you change code or touch the tracker.

- **Tracker.** <one line>. Operations are in `docs/agents/issue-tracker.md`.
- **Tests.** `<full-suite command>`. The testing tier of a change follows the critical paths in `docs/agents/project.md`.
- **Domain docs.** `GLOSSARY.md` and `docs/adr/`, <layout>. Use glossary terms in names, tickets, and tests. Say so when your output contradicts an ADR. A new term or a hard-to-reverse decision goes through the `domain-modeling` skill. If the files do not exist, proceed without them.
```

The `/droid-stack:correct` skill keeps its rule table in this same file under its own heading. Do not create a second rules file for it.

## Files from an earlier setup

| Found | Action |
|---|---|
| `docs/agents/triage-labels.md` | Carry any custom `ready-for-agent` label into the table in `project.md`. Offer to delete the file. |
| `docs/agents/domain.md` | Its rules now live in the `## Agent skills` block. Offer to delete the file. |
| `docs/agents/issue-tracker.md` from the older seed | Diff it against the current seed. Offer the changes. Keep the user's edits. |
| `CONTEXT.md` or `CONTEXT-MAP.md` | Offer `git mv` to `GLOSSARY.md` or `GLOSSARY-MAP.md`. |
| An `## Agent skills` block with `### Triage labels` | Replace the block content with the block above. |
