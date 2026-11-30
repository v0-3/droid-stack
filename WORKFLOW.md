# team-stack workflow

One page for developers and QA. Every command takes the plugin prefix `team-stack:`.

## Set up, once

1. Install the plugin. Your lead gives you the one command or the marketplace entry. See `skills/setup-team-stack/references/install.md`.
2. In the project, run `/team-stack:setup-team-stack`. The first person answers the team questions (tracker, stack and test commands, critical paths, labels) and commits `docs/agents/` and the `## Agent skills` block. Everyone after that only picks their models.
3. Run it again any time. It adds what is missing and asks before it changes a file.

## The stages

| # | Stage | You type | Owner | Goes in | Comes out |
|---|---|---|---|---|---|
| 1 | Grill the requirements | `/team-stack:grill-with-docs <idea>` | planning | An idea | Settled decisions in the chat, `GLOSSARY.md` terms, ADRs |
| 2 | Spec | `/team-stack:to-spec` | planning | The same chat | A spec on the tracker, with confirmed test seams and tiers |
| 3 | Tickets | `/team-stack:to-tickets` | planning | The same chat, or a spec reference | One ticket per PR: what to build, pass-or-fail acceptance criteria, tier, blockers |
| 4 | Build | `/team-stack:poteto-mode <ticket>` | pstack | One ticket, in a fresh chat | Verified commits. The reply names the tier and shows the evidence |
| 5 | Debug and review | `/team-stack:poteto-mode <symptom>. repro first`, `/team-stack:interrogate`, `/team-stack:no-comments`, `/team-stack:blast-radius` | pstack | A bug or a diff | A root-cause fix, or findings that a run proved |
| 6 | PR and QA handoff | Happens at the end of stage 4. Or `/team-stack:poteto-mode open the pr` | pstack | A finished ticket | A PR, and one comment on the ticket with each criterion, its evidence, and how to run it. Label `ready-for-qa` |

Keep stages 1 to 3 in one chat so the decisions stay in context. Start a fresh chat for each ticket. Skip the spec when the work fits one session. Skip the tickets when the change is one or two files.

## How one stage feeds the next

- The spec records only what the grilling decided. If the spec surprises you, the grilling was too shallow.
- A ticket is a complete prompt for stage 4. What to build is the goal, the acceptance criteria are the done check, and the tier sets the tests. Nobody translates it.
- The build ends by checking every acceptance criterion on the real app or command, not only the test suite.
- QA starts from the handoff comment. Each criterion reads `pass` with evidence, or `unproven` with the reason. Unproven is yours to check first.

## Testing tiers

| Tier | Applies to | Tests |
|---|---|---|
| **critical** | Core business logic, auth and permissions, payments, data integrity, migrations, public APIs, and the critical paths in `docs/agents/project.md` | Failing test first, then the code, then refactor |
| **standard** | New features and non-trivial changes outside critical paths | Tests with or after the code, for the main behavior and the key edge cases |
| **minor** | Copy, styling, config, small refactors, low-risk bug fixes | No new tests. The existing suite runs. A regression test only for a bug fix where it is cheap |

- `/team-stack:to-tickets` suggests the tier on each ticket, as a `Tier` section and a `tier:` label, so QA sees it from the start.
- The build states `Tier: <tier>, <reason>` in one line before its first edit and keeps going. To override, reply with the tier you want.
- Unsure between two tiers, the higher one wins. One critical file makes the whole change critical.
- Every tier runs the full suite before done.

## For QA

- Filter the tracker by `ready-for-qa`. The tier label tells you how much automated coverage to expect.
- To drive the app the way the agents do, use the project's `/verify-<app>` skill. If the project has none, ask for `/team-stack:create-verification-skill`.
- A criterion that fails goes back to the ticket as a comment. The developer reruns `/team-stack:poteto-mode <ticket>` with it.

## When you are stuck

- `/team-stack:poteto-help <question>` picks the skill for a situation.
- `/team-stack:how`, `/team-stack:why`, and `/team-stack:teach` explain code before anyone changes it.
- A fork you could settle by running something gets a prototype, not a meeting: `/team-stack:poteto-mode prototype a few options for <thing>`.
