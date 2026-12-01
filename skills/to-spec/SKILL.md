---
name: to-spec
description: "Planning stage 2. Turn the current conversation into a spec and publish it to the project tracker. No interview, only synthesis of decisions already made. Use for /droid-stack:to-spec, after /droid-stack:grill-with-docs and before /droid-stack:to-tickets, when the work spans several sessions."
disable-model-invocation: true
---

# To spec

Record what this conversation already decided, so a fresh session can build from it. Do not interview the user and do not decide anything new. A statement in the spec that the user never made is a defect.

Work that fits one session needs no spec. Say so and point to `/droid-stack:to-tickets` or `/droid-stack:droid-mode`.

Read `docs/agents/project.md` and `docs/agents/issue-tracker.md` first. If either is missing, tell the user to run `/droid-stack:setup-droid-stack` and stop.

## Process

1. Explore the repo if you have not. Use `GLOSSARY.md` terms throughout and respect the ADRs for the area.
2. Sketch the seams where the feature is tested. A seam is the public boundary where a test observes behavior without reaching inside. Prefer an existing seam, take the highest one that works, and propose as few as possible. One is ideal. Show the seams and the testing tier of each area (the `../principle-test-by-risk-tier/SKILL.md` table against the critical paths in `docs/agents/project.md`), and wait for the user to confirm.
3. Write the spec from the template and publish it per `docs/agents/issue-tracker.md`. Do not label it `ready-for-agent`. That label marks tickets an agent may pick up, and a spec is not one.

Leave out file paths and code. They go stale. The one exception is a snippet from a prototype that states a decision more exactly than prose, such as a state machine, a schema, or a type shape. Inline it, trimmed, and say it came from a prototype.

## Template

```markdown
## Problem
The problem, from the user's side.

## Solution
The solution, from the user's side.

## User stories
1. As a <actor>, I want <feature>, so that <benefit>.

One story per distinct behavior the conversation settled. Add none it did not. For structural work with no user-facing change, drop this section.

## Implementation decisions
Modules built or changed and their interfaces, architectural decisions, schema changes, API contracts, specific interactions.

## Testing decisions
The seams the user confirmed. The testing tier of each area, with the reason. Prior art for these tests in the codebase.

## Out of scope
What this spec refuses, stated plainly.

## Notes
Anything else a builder needs.
```

**Reply:** the spec's reference, the seams and tiers in two or three lines, and the next step for the user to type: `/droid-stack:to-tickets` in this same conversation, so the spec does not have to be fetched back.
