# Project files

Everything here is per project and is committed. Write only what is missing or wrong. For an existing file, show the diff and wait.

## `docs/agents/project.md`

The one place for team inputs. Fill every `<...>` from detection and the user's answers. Leave no placeholder. Write `none` where a command does not exist.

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
- Testers pick up tickets labeled ready-for-qa.
```

Default the domain layout to single-context, one `GLOSSARY.md` and `docs/adr/` at the root, without asking. Offer multi-context only when the repo has workspace packages that each hold their own source tree.

## `docs/agents/issue-tracker.md`

Copy the seed that matches the tracker type from this folder: [tracker-github.md](tracker-github.md), [tracker-gitlab.md](tracker-gitlab.md), or [tracker-local.md](tracker-local.md). For another tracker, write the file from the user's paragraph and cover the same headings as the GitHub seed.

The code host decides how pull requests are opened: `gh pr` on GitHub, `glab mr` on GitLab. It can differ from the tracker. A GitHub or GitLab tracker needs a reachable repo. When no git remote points at the host, get the URL from the user and add the remote. Done when `gh repo view` or `glab repo view` prints the project.

## Labels

For GitHub or GitLab, create each label in the table that the tracker lacks, with `gh label create <name>` or `glab label create --name <name>`. List the existing labels first, and never create a label that the table maps to an existing one.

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
