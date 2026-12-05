---
name: to-tickets
description: "Planning stage 3. Break a spec, a plan, or the current conversation into tracer-bullet tickets, each with pass-or-fail acceptance criteria, its blocking tickets, and a suggested testing tier, and publish them to the project tracker. Use for /droid-stack:to-tickets, and for any plan that spans several PRs."
disable-model-invocation: true
---

# To tickets

Break the work into tickets. One ticket is one vertical slice, one PR, and one fresh `/droid-stack:droid-mode` session. This skill owns the breakdown. It does not build.

A change of one or two files with an obvious approach needs no tickets. Say so and point to `/droid-stack:droid-mode`.

Read `docs/agents/project.md` and `docs/agents/issue-tracker.md` first. If either is missing, tell the user to run `/droid-stack:setup-droid-stack` and stop.

## Process

### 1. Gather

Work from the conversation. If the user passed a spec path, an issue number, or a URL, fetch it per `docs/agents/issue-tracker.md` and read the body and comments. Explore the code if you have not. Use `GLOSSARY.md` terms in titles and bodies and respect the ADRs for the area.

An open question that a run can settle is not a ticket. Settle it first per `../droid-mode/playbooks/prototype.md`. Ask the user only for a product or preference call.

### 2. Slice

- Each ticket cuts a narrow, complete path through every layer it needs (schema, API, UI, tests). No ticket holds one layer only.
- Each ticket can be demoed or verified alone, and fits one fresh context window.
- Prefactoring that makes the change easy comes first, as its own tickets.
- Give each ticket its blocking tickets, the ones that must finish before it starts. A ticket with none can start now.

A wide refactor is one mechanical change, such as renaming a column or retyping a shared symbol, that breaks call sites across the codebase. Default to one ticket that migrates every caller with a codemod and deletes the old form in the same wave (`../principle-migrate-callers-then-delete-legacy-apis/SKILL.md`). When one ticket cannot hold it, use batch tickets on a shared integration branch that all block a final integrate-and-verify ticket, where green is promised. Use expand, migrate, contract with the old form kept alive only when outside consumers need the old form or trunk must stay releasable between batches.

### 3. Write the criteria and the tier

- **Acceptance criteria** are checks that pass or fail. Write each as an action and the result you observe on the real surface, such as a command and its output, a UI flow and what appears, or a stored value. Each must fail at the commit the builder starts from and must not depend on another ticket's work. Tests passing is never the only criterion for a change a user can see.
- **Tier** is one of `critical`, `standard`, or `minor`. Suggest it from the table in `../principle-test-by-risk-tier/SKILL.md` and the critical paths in `docs/agents/project.md`, with a reason of a few words. When unsure, take the higher. The builder confirms or adjusts it.

### 4. Quiz the user

Show the breakdown as a numbered list, one block per ticket: title, blocked by, tier and reason, and what it delivers. Ask whether the granularity is right, whether each blocking edge really gates, whether any tier is wrong, and what to merge or split. Iterate until the user approves. Publish nothing before that.

### 5. Publish

Publish in dependency order, blockers first, per `docs/agents/issue-tracker.md`. On a real tracker use native blocking links where they exist, make each ticket a sub-issue of its source issue, and apply the `ready-for-agent` and tier labels from `docs/agents/project.md`. On the local tracker write one file per ticket. Do not close or edit the parent.

```markdown
## What to build
The end-to-end behavior this ticket makes work, from the user's side. Not a layer-by-layer list.

## Acceptance criteria
- [ ] <action, and the result that shows it works>

## Tier
<critical | standard | minor>: <reason>

## Blocked by
<references, or "None. Can start now.">
```

The local file adds a `# <NN>: <title>` heading and a `Status: ready-for-agent` line above this body. Omit `## Blocked by` when the tracker holds the edges natively. Add `## Parent` with the source issue's title and reference when there is one. The builder reads the parent spec's decisions, so repeat none of them. With no parent spec, add `## Decisions` with the settled decisions that bind this slice and that its criteria do not state, such as an interface, a test seam, or what the slice refuses to do.

Leave out file paths and code, with the same prototype-snippet exception as the spec.

**Reply:** the ticket references in dependency order with tier and blockers, which can start now, and the next step for the user to type: `/droid-stack:droid-mode <ticket>` in a fresh session per ticket, blockers first. For the whole set, `/droid-stack:droid-mode <parent>`, or the ticket list when there is no parent. It builds every unblocked ticket at once, each on its own PR, and hands each to automated QA.
