# droid-stack workflow

One page for developers and QA. Every command takes the plugin prefix `droid-stack:`.

## Set up, once

1. Install the plugin with `/plugin marketplace add v0-3/droid-stack`, then `/plugin install droid-stack@droid-stack`. For a project-wide install or a fork, see `skills/setup-droid-stack/references/install.md`.
2. In the project, run `/droid-stack:setup-droid-stack`. The first person answers the team questions (tracker, stack and test commands, critical paths, labels) and commits `docs/agents/` and the `## Agent skills` block. Everyone after that only picks their models.
3. Run it again any time. It adds what is missing and asks before it changes a file.

## The stages

| # | Stage | You type | Owner | Goes in | Comes out |
|---|---|---|---|---|---|
| 1 | Grill the requirements | `/droid-stack:grill-with-docs <idea>` | planning | An idea | Settled decisions in the chat, `GLOSSARY.md` terms, ADRs |
| 2 | Spec | `/droid-stack:to-spec` | planning | The same chat | A spec on the tracker, with confirmed test seams and tiers |
| 3 | Tickets | `/droid-stack:to-tickets` | planning | The same chat, or a spec reference | One ticket per PR: what to build, pass-or-fail acceptance criteria, tier, blockers |
| 4 | Build | `/droid-stack:droid-mode <ticket>`, or `/droid-stack:droid-mode <spec or parent issue>` for all its tickets | pstack | One ticket in a fresh chat, or a spec or parent whose unblocked tickets build at once, one owner each | Verified commits. The reply names the tier and shows the evidence |
| 5 | Debug | `/droid-stack:droid-mode <symptom>. repro first` | pstack | A bug | A root-cause fix, with the repro failing before it and passing after |
| 6 | PR and QA handoff | Happens at the end of stages 4 and 5. Or `/droid-stack:droid-mode open the pr` | pstack | A finished ticket | A test review at the critical and standard tiers, a PR, and one comment on the ticket with each criterion, its evidence, the committed check that covers it, how to run it, and a test plan for what no check covers. Label `ready-for-qa` |
| 7 | QA | `/droid-stack:qa-run <ticket>` runs at the end of stage 6, on the tiers `docs/agents/project.md` runs it on. A person checks what it leaves, starting from its comment, or the whole ticket from the handoff comment on other tiers | QA agent, then a person | A ticket labeled `ready-for-qa` | A pass stated on the ticket, or the ticket sent back with the criterion that failed |
| 8 | Land | `/droid-stack:droid-mode babysit this pr` gets CI and review threads clear. After QA passes, `/droid-stack:droid-mode land the stack`, or merge by hand | pstack | A PR that passed QA | A merged PR and a closed ticket |

Keep stages 1 to 3 in one chat so the decisions stay in context. Start a fresh chat for each ticket, or give the spec or parent issue to one chat, which builds every unblocked ticket at once. Skip the spec when the work fits one session. Skip the tickets when the change is one or two files.

The build already strips slop and comments before the PR. For a second review of a diff, `/droid-stack:interrogate` has other models try to break it, and `/droid-stack:blast-radius` looks for breakage outside it.

## How one stage feeds the next

- The spec records only what the grilling decided. If the spec surprises you, the grilling was too shallow.
- A ticket, with the spec it names as its parent, is a complete prompt for stage 4. What to build is the goal, the acceptance criteria are the done check, and the tier sets the tests. The spec's decisions bind the build, and a ticket with no spec carries its own under Decisions. Nobody translates it.
- A ticket can start once each blocker is merged or ready for QA. On a blocker that is only ready for QA, the build stacks its PR on the blocker's PR. A later change to the lower PR then means a restack of the upper one.
- The build ends by checking every acceptance criterion on the real app or command, not only the test suite.
- At the critical and standard tiers, `/droid-stack:test-review` runs before the PR. A test engineer that did not write the change checks the tests against the criteria. A gap counts only when breaking the code leaves the suite green.
- QA starts from the handoff comment. Each criterion reads `pass` with evidence, or `unproven` with the reason. Unproven is yours to check first. A criterion that no automated test covers comes with a test plan.

## Testing tiers

| Tier | Applies to | Tests |
|---|---|---|
| **critical** | Core business logic, auth and permissions, payments, data integrity, migrations, public APIs, and the critical paths in `docs/agents/project.md` | Failing test first, then the code, then refactor |
| **standard** | New features and non-trivial changes outside critical paths | Tests with or after the code, for the main behavior and the key edge cases |
| **minor** | Copy, styling, config, small refactors, low-risk bug fixes | No new tests. The existing suite runs. A regression test only for a bug fix where it is cheap |

- `/droid-stack:to-tickets` suggests the tier on each ticket, as a `Tier` section and a `tier:` label, so QA sees it from the start.
- The build states `Tier: <tier>, <reason>` in one line before its first edit and keeps going. To override, reply with the tier you want.
- Unsure between two tiers, the higher one wins. One critical file makes the whole change critical.
- Every tier runs the full suite before done. Before a push, `droid-mode` runs the gate from `docs/agents/project.md` once per tree state, and a `droid-agent` in its own worktree cannot finish while the gate fails.
- At the critical and standard tiers, each acceptance criterion gets a committed check: a test in the suite, or an executable check in the acceptance folder that `docs/agents/project.md` names.
- The tier also sets the builder's reasoning effort: `xhigh` for critical, `high` for standard, `medium` for minor, lowered by a smaller budget.
- Critical and standard changes get `/droid-stack:test-review` before the PR. In a critical bug fix, a separate test engineer writes the failing test from the bug report, without the fix.

## For QA

- Filter the tracker by `ready-for-qa`. The tier label tells you how much automated coverage to expect.
- On a tier that `docs/agents/project.md` does not run automated QA on, start from the handoff comment. Check what it marks `unproven` or `manual` first, with its test plans.
- Start from the `## Automated QA` comment when there is one. A tester agent that did not write the change checked each criterion on the real app at the PR head. At the tiers `docs/agents/project.md` lets it sign off, its `QA pass.` is the pass. Otherwise check what it lists, blocked criteria first. Rerun it on any ticket with `/droid-stack:qa-run <ticket>`.
- To drive the app the way the agents do, use the project's `/verify-<app>` skill. If the project has none, ask for `/droid-stack:create-verification-skill`.
- To see which criteria have automated tests before you test by hand, run `/droid-stack:test-review <PR>`. On a PR you did not write, it reports and changes nothing.
- A criterion that fails sends the ticket back. Comment with what you saw, untick the criterion, and move the label from `ready-for-qa` back to `ready-for-agent`. The developer reruns `/droid-stack:droid-mode <ticket>`, which continues on the same PR and hands off again.
- QA comes before the merge. When every criterion passes, say so on the ticket, and the developer lands the PR.

## Working alone

You are the developer and the QA. Spend agents where a second look pays, and let scripts check the rest.

- In `/droid-stack:setup-droid-stack`, take the one-developer answer for automated QA: it runs on `critical` and signs off `none`.
- A minor ticket gets the gate and CI. A standard ticket also gets the test review, which proves its tests fail when the code breaks, so CI keeps catching that break on every later PR. A critical ticket also gets the tester agent. Then you check what the handoff leaves, as in For QA, and land the PR.
- Build `/verify-<app>` once with `/droid-stack:create-verification-skill`, put the criteria's checks in the acceptance folder, and accept the CI job that setup offers. CI reruns them on every PR, so they cost CI minutes and no tokens.
- When checks cannot reach most criteria, as in an app that is mostly UI, set the line to `critical and standard` so the tester drives the app on standard tickets too.

## Spend and parallel work

- A small, obvious edit needs no `/droid-stack:droid-mode`. The mode spends extra tokens on subagents and review panels, so keep it for work where a wrong change costs something.
- To spend less, rerun `/droid-stack:setup-droid-stack` and pick a smaller budget.
- Two tickets at once need two worktrees. Agents in one checkout fight over the files, the ports, and the build output.
- `/droid-stack:droid-mode <spec or parent issue>` builds up to three tickets at once, each in its own worktree, and stacks a PR only on its blockers. An order you give is the landing order, not a build order, unless you say one at a time.
- Autopilot (`/droid-stack:droid-mode autopilot these tickets, but don't merge`) adds a verification swarm per PR on top. Use it only after you have watched one such ticket built, and when every criterion can be checked by a command or the project's `/verify-<app>` skill.

## When you are stuck

- `/droid-stack:droid-help <question>` picks the skill for a situation.
- `/droid-stack:how`, `/droid-stack:why`, and `/droid-stack:teach` explain code before anyone changes it.
- A fork you could settle by running something gets a prototype, not a meeting: `/droid-stack:droid-mode prototype a few options for <thing>`.
