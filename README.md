# droid-stack

**One skillset for developers and QA, for Claude Code.**

Grill the requirements, write the spec, cut the tickets, then build, review, and hand each ticket to QA. Each stage is one slash command. Planning comes from [mattpocock/skills](https://github.com/mattpocock/skills). Everything from implementation onward is [pstack](https://github.com/cursor/plugins/tree/main/pstack). A risk-tiered testing policy, a test engineer adapted from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills), a QA handoff, and one setup skill join them. It works for projects on GitHub and on GitLab.

```
     GRILL          SPEC        TICKETS        BUILD           QA           LAND
   ┌───────┐     ┌───────┐     ┌───────┐     ┌───────┐     ┌───────┐     ┌───────┐
   │  Idea │ ──▶ │  Spec │ ──▶ │ Slice │ ──▶ │  Code │ ──▶ │ Check │ ──▶ │ Merge │
   │ Decide│     │ Seams │     │  Tier │     │ Proof │     │  Pass │     │ Close │
   └───────┘     └───────┘     └───────┘     └───────┘     └───────┘     └───────┘
grill-with-docs   to-spec      to-tickets    droid-mode      tester      droid-mode
                                                 ▲             │
                                                 └─ QA fails ──┘
```

Run `/droid-stack:setup-droid-stack` once per project before the first stage. Keep grill, spec, and tickets in one chat. Give each ticket a fresh chat. The one-page guide is [WORKFLOW.md](WORKFLOW.md).

---

## Commands

Every skill is a slash command with the plugin prefix `droid-stack:`. These are the ones that map to the workflow.

| What you're doing | Command | Key principle |
|---|---|---|
| Set up a project | `/droid-stack:setup-droid-stack` | Safe to re-run |
| Settle the requirements | `/droid-stack:grill-with-docs <idea>` | Every decision settled before a spec |
| Write the spec | `/droid-stack:to-spec` | Record decisions, make none |
| Cut the tickets | `/droid-stack:to-tickets` | One ticket per PR, pass-or-fail criteria, a tier |
| Build a ticket | `/droid-stack:droid-mode <ticket>` | State the tier, then prove it works |
| Build every ticket of a spec or parent issue | `/droid-stack:droid-mode <spec or parent issue>` | Tickets wait only on their blockers |
| Fix a bug | `/droid-stack:droid-mode <symptom>. repro first` | Failing before, passing after |
| Open the PR and hand off to QA | `/droid-stack:droid-mode open the pr` | Every criterion with its evidence |
| Check a change's tests, before the PR or in QA | `/droid-stack:test-review` | A gap counts only when breaking the code leaves the suite green |
| QA a ticket on the real app | `/droid-stack:qa-run <ticket>` | A tester that did not write the change |
| Get a PR through CI and review | `/droid-stack:droid-mode babysit this pr` | One PR at a time |
| Land after QA passes | `/droid-stack:droid-mode land the stack` | Land only what was verified |
| Stress-test a diff | `/droid-stack:interrogate` | Only findings proven by a run survive |
| Find breakage outside the diff | `/droid-stack:blast-radius` | Prove the one fact it's safe because of |
| Understand code before changing it | `/droid-stack:how`, `/droid-stack:why`, `/droid-stack:teach` | Explain before you edit |
| Find the right skill | `/droid-stack:droid-help <question>` | Ask, don't guess |

Five skills also load from plain words when the task matches: `setup-droid-stack`, `domain-modeling`, `deslop`, `control-ui`, and `control-cli`. The rest are slash-only, and `droid-mode` routes to them itself during a run.

**Ticket queue.** `/droid-stack:droid-mode <spec or parent issue>` builds every ticket whose blockers allow it at once, up to three, each in its own worktree with its own PR. One brief of the code they share saves each builder from exploring it again. Each ticket ends with a QA handoff, and with automated QA on the tiers the project runs it on. Nothing merges.

**Autopilot.** `/droid-stack:droid-mode autopilot these tickets, but don't merge` builds a queue of tickets with one owner per PR and stops when each PR is verified and green. Use it after you have watched one such ticket built, and only when every criterion can be checked by a command or the project's `/verify-<app>` skill.

**Working alone.** Take setup's one-developer answer for automated QA, and the tester agent runs only on critical tickets. Standard tickets rely on the test review and CI, and you check what each handoff leaves. See [Working alone](WORKFLOW.md#working-alone).

---

## Quick start

droid-stack is a Claude Code plugin, served from the marketplace in this repository.

Inside Claude Code:

```
/plugin marketplace add v0-3/droid-stack
/plugin install droid-stack@droid-stack
```

On Claude Code 2.1.275 or later, one line does both: `/plugin install droid-stack --marketplace v0-3/droid-stack`.

From a shell:

```bash
claude plugin marketplace add v0-3/droid-stack
claude plugin install droid-stack@droid-stack
```

Then, in each project:

```
/droid-stack:setup-droid-stack
```

The first person on a project answers the team questions (tracker, stack and test commands, critical paths, labels) and commits `docs/agents/` and the `## Agent skills` block. Everyone after that only picks their models and budget.

<details>
<summary><b>Install it for everyone in a project</b></summary>

```bash
claude plugin marketplace add v0-3/droid-stack --scope project
```

Commit the `.claude/settings.json` it writes. Teammates get the marketplace when they trust the folder.

</details>

<details>
<summary><b>Update, confirm, remove</b></summary>

| Goal | Command |
|---|---|
| Update | `claude plugin update droid-stack@droid-stack`, or turn on auto-update for the marketplace in `/plugin` |
| Confirm the skills loaded | `claude plugin details droid-stack` lists the skills and their projected token cost |
| Remove | `claude plugin uninstall droid-stack@droid-stack` |

Releases follow the `version` in `plugin.json`. An install updates only when that version changes, so a commit on `main` that does not raise it reaches no one.

</details>

<details>
<summary><b>Already have pstack or mattpocock/skills installed?</b></summary>

droid-stack already contains pstack, the planning skills, and `deslop`, `control-ui`, and `control-cli`. A second copy of `droid-mode` (pstack calls it `poteto-mode`) or `to-tickets` gives contradictory instructions. `/droid-stack:setup-droid-stack` reports each copy as `duplicate`. The commands to remove them are in [install.md](skills/setup-droid-stack/references/install.md#remove-duplicates). addyosmani's `agent-skills` plugin is reported as a `conflict`, because its `test-driven-development` skill requires a failing test first in every tier. See [Conflicts](skills/setup-droid-stack/references/install.md#conflicts).

</details>

<details>
<summary><b>SSH errors?</b></summary>

If adding the marketplace fails with `git@github.com: Permission denied (publickey)`, add it by its HTTPS URL:

```
/plugin marketplace add https://github.com/v0-3/droid-stack.git
/plugin install droid-stack@droid-stack
```

</details>

<details>
<summary><b>Local development</b></summary>

```bash
git clone https://github.com/v0-3/droid-stack.git
claude --plugin-dir /path/to/droid-stack
```

</details>

---

## All 63 skills

38 workflow skills and 25 principles. `droid-mode` also carries 24 [playbooks](#droid-mode-playbooks).

### Start here

| Skill | What it does | Use when |
|---|---|---|
| [setup-droid-stack](skills/setup-droid-stack/SKILL.md) | Writes the project facts (stack, test commands, critical paths), the tracker and its labels, the agent-instructions block, and your per-role models. Reports duplicate installs | Once per project and once per person, and whenever a skill reports missing setup |
| [droid-help](skills/droid-help/SKILL.md) | Picks the skill, playbook, or principle for a situation | You don't know which command fits |

### Plan

| Skill | What it does | Use when |
|---|---|---|
| [grill-with-docs](skills/grill-with-docs/SKILL.md) | Interviews you until every decision is settled. Writes glossary terms and ADRs as they resolve | Stage 1, before a spec or tickets |
| [to-spec](skills/to-spec/SKILL.md) | Turns the conversation into a spec on the tracker. Synthesis only, no new interview | Stage 2, when the work spans several sessions |
| [to-tickets](skills/to-tickets/SKILL.md) | Breaks a spec or plan into tracer-bullet tickets with pass-or-fail criteria, blockers, and a suggested tier | Stage 3, for any plan that spans several PRs |
| [domain-modeling](skills/domain-modeling/SKILL.md) | Sharpens `GLOSSARY.md` terms and records hard-to-reverse decisions as ADRs | A term is fuzzy or overloaded, or a decision should be on record |

### Build

| Skill | What it does | Use when |
|---|---|---|
| [droid-mode](skills/droid-mode/SKILL.md) | The build runner. Matches the task to a playbook, states the tier, delegates to subagents, and verifies on the real artifact | Stages 4 to 8: build, debug, open the PR, babysit, land |
| [architect](skills/architect/SKILL.md) | Sketches types, signatures, and module structure before code, then stays in the loop | Non-trivial work where code first would lock in the wrong shape |
| [tdd](skills/tdd/SKILL.md) | Failing test first, then the code | Required for critical-tier changes. Elsewhere when asked, or when a bug has a cheap local test |
| [arena](skills/arena/SKILL.md) | Runs N candidates at the same task, picks a base, and grafts in the best parts of the rest | One attempt would lock in the wrong shape |
| [swarm](skills/swarm/SKILL.md) | Fans out N parallel workers and returns one report | Parallel coverage, races, gauntlets, exploration |
| [figure-it-out](skills/figure-it-out/SKILL.md) | Designs an auditable playbook, runs a hypothesis loop, and logs decisions | Large migrations, or ambitious work no playbook fits |
| [show-me-your-work](skills/show-me-your-work/SKILL.md) | Keeps a TSV decision log: what, why, evidence, result | Long or unattended runs a human reviews later |
| [typescript-best-practices](skills/typescript-best-practices/SKILL.md) | TypeScript conventions | Reading or editing `.ts` or `.tsx` files |

### Verify

| Skill | What it does | Use when |
|---|---|---|
| [control-ui](skills/control-ui/SKILL.md) | Builds a local browser/CDP harness to drive and inspect a web, IDE, or Electron UI | UI checks, screenshots, perf profiles, visual diffs, UI bugs |
| [control-cli](skills/control-cli/SKILL.md) | Builds a local harness to drive, inspect, and profile a CLI or TUI | CLI UX checks, startup regressions, leaks, hangs |
| [create-verification-skill](skills/create-verification-skill/SKILL.md) | Generates a project-local `/verify-<app>` skill that drives your app the way a user does | The project has no scripted way to prove its behavior |
| [maintain-verification-skill](skills/maintain-verification-skill/SKILL.md) | Audits that verification skill and its feature map against the source and a live session | Periodically, after the app changes |
| [benchmark-checklist](skills/benchmark-checklist/SKILL.md) | Vets a perf measurement before you report or act on it | You ran a benchmark, or you claim a speedup or regression |
| [test-review](skills/test-review/SKILL.md) | Scans the diff for weakened tests, then has the `test-engineer` agent map the tests to the acceptance criteria and prove each gap by breaking the code. Fixes the accepted gaps, or only reports on someone else's PR | Before the PR at the critical or standard tier, and in QA |
| [qa-run](skills/qa-run/SKILL.md) | Has the `qa-tester` agent check each acceptance criterion on the real app at the PR head, posts the result on the ticket, and passes it at the tiers the project allows or sends it back | At the end of the QA handoff, on the tiers the project runs it on, and whenever QA wants a fresh pass |

### Review and clean up

| Skill | What it does | Use when |
|---|---|---|
| [interrogate](skills/interrogate/SKILL.md) | Adversaries on other models try to break a change or design. Only findings proven by a run survive | Adversarial or multi-model review |
| [blast-radius](skills/blast-radius/SKILL.md) | Finds what a change could break outside the diff, and proves by running code the one fact it's safe because of | A small diff you don't trust |
| [deslop](skills/deslop/SKILL.md) | Removes AI-generated code slop and cleans up code style | Before commit |
| [no-comments](skills/no-comments/SKILL.md) | Spawns the `comment-sicko` reviewer, fixes the accepted findings, and offers encodings for claimed constraints | Before review |
| [unslop](skills/unslop/SKILL.md) | Cuts AI tells from any writing | Any prose, replies included |
| [technical-writing](skills/technical-writing/SKILL.md) | Layered standard: Diátaxis structure, Google developer style, STE instruction rules, Global English | Docs, RFCs, READMEs, PR descriptions, commit messages |

### Understand and explain

| Skill | What it does | Use when |
|---|---|---|
| [how](skills/how/SKILL.md) | Explains how a subsystem works at runtime and where new code belongs | Before changing unfamiliar code |
| [why](skills/why/SKILL.md) | A cited read on why code works the way it does: decisions, tradeoffs, regressions | Design rationale, postmortems, thresholds |
| [teach](skills/teach/SKILL.md) | Runs `how` and `why` and weaves them into one explanation | You want to really understand a change or subsystem |
| [recall](skills/recall/SKILL.md) | Rebuilds your recent working context from chat history, live state, and the shared record | Resuming work, "where did I leave off" |
| [ketchup](skills/ketchup/SKILL.md) | Catches you up on what changed in this chat and lists every item waiting on you | Coming back to a long chat |
| [bro](skills/bro/SKILL.md) | Restates the last message in plain language | The last reply was too dense |

### Frame the problem

| Skill | What it does | Use when |
|---|---|---|
| [in-your-own-words](skills/in-your-own-words/SKILL.md) | Restates what the agent thinks your goals and problem are | Checking the agent understood before it starts |
| [sharpen](skills/sharpen/SKILL.md) | Makes a task deeper, not bigger, then rewrites the prompt | A prompt that is vague or shallow |
| [reframe](skills/reframe/SKILL.md) | Teaches the expert words for what you are building, then rewrites your description with them | You lack the vocabulary for the problem |

### Improve the agent

| Skill | What it does | Use when |
|---|---|---|
| [correct](skills/correct/SKILL.md) | Finds mistakes agents keep repeating in this repo and makes each impossible: architecture, then types, a lint, a test, and docs last | Each time you correct the agent on a repeat mistake |
| [reflect](skills/reflect/SKILL.md) | Mines the transcript for durable learnings and turns each into an edit to an existing skill | The end of a session with lessons worth keeping |

### Principles

`droid-mode` reads a principle in full when it applies one. Each is also a skill you can call as `/droid-stack:principle-<name>`.

| Group | Principle | Apply when |
|---|---|---|
| Core | [laziness-protocol](skills/principle-laziness-protocol/SKILL.md) | Before writing code, refactoring, or sizing a diff. Take the first option that fully works, and bias to deletion |
| Core | [foundational-thinking](skills/principle-foundational-thinking/SKILL.md) | Before writing logic. Get the data structures right first |
| Core | [redesign-from-first-principles](skills/principle-redesign-from-first-principles/SKILL.md) | Integrating a new requirement into an existing design |
| Core | [attack-the-premise](skills/principle-attack-the-premise/SKILL.md) | Two fixes that share one premise failed the same gate |
| Core | [subtract-before-you-add](skills/principle-subtract-before-you-add/SKILL.md) | Sequencing an addition, refactor, or rewrite. Remove dead weight first |
| Core | [minimize-reader-load](skills/principle-minimize-reader-load/SKILL.md) | Code that is hard to trace. Collapse one-caller wrappers, shrink mutable scope |
| Core | [outcome-oriented-execution](skills/principle-outcome-oriented-execution/SKILL.md) | Planned rewrites and migrations. Converge on the target, skip throwaway compatibility |
| Core | [experience-first](skills/principle-experience-first/SKILL.md) | Product, UX, or scope tradeoffs. User delight over implementation convenience |
| Core | [exhaust-the-design-space](skills/principle-exhaust-the-design-space/SKILL.md) | A novel decision with no precedent. Compare 2 or 3 prototypes first |
| Core | [build-the-lever](skills/principle-build-the-lever/SKILL.md) | Any non-trivial work. Build the tool that does or proves it |
| Architecture | [model-the-domain](skills/principle-model-the-domain/SKILL.md) | Stateful logic, or code that branches a lot on one shape |
| Architecture | [boundary-discipline](skills/principle-boundary-discipline/SKILL.md) | Wiring validation or error handling. Guard at boundaries, trust internal types |
| Architecture | [type-system-discipline](skills/principle-type-system-discipline/SKILL.md) | Designing types. Make illegal states unrepresentable |
| Architecture | [make-operations-idempotent](skills/principle-make-operations-idempotent/SKILL.md) | Commands and loops that run amid crashes and retries |
| Architecture | [migrate-callers-then-delete-legacy-apis](skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | A new internal API while old callers exist. Migrate and delete in one wave |
| Architecture | [separate-before-serializing-shared-state](skills/principle-separate-before-serializing-shared-state/SKILL.md) | Concurrent actors might write the same state. Remove the sharing first |
| Verification | [prove-it-works](skills/principle-prove-it-works/SKILL.md) | Before declaring done. Check the real artifact, not a proxy |
| Verification | [fix-root-causes](skills/principle-fix-root-causes/SKILL.md) | Debugging. Fix where the system first went wrong |
| Verification | [sequence-verifiable-units](skills/principle-sequence-verifiable-units/SKILL.md) | Multi-step work. Small units that each end in a check |
| Verification | [test-behavior-not-implementation](skills/principle-test-behavior-not-implementation/SKILL.md) | Writing or keeping a test. Assert what users observe |
| Verification | [explain-the-number](skills/principle-explain-the-number/SKILL.md) | Before you trust or report a number you measured |
| Verification | [test-by-risk-tier](skills/principle-test-by-risk-tier/SKILL.md) | Before planning tests, or giving a ticket a tier. See [Testing tiers](#testing-tiers) |
| Delegation | [guard-the-context-window](skills/principle-guard-the-context-window/SKILL.md) | Context is filling up. Route bulk to subagents, keep summaries |
| Delegation | [never-block-on-the-human](skills/principle-never-block-on-the-human/SKILL.md) | Tempted to ask "should I do X?" on reversible work |
| Meta | [encode-lessons-in-structure](skills/principle-encode-lessons-in-structure/SKILL.md) | Writing the same instruction twice. Make it a lint or check instead |

---

## droid-mode playbooks

`droid-mode` matches each task to a playbook in [`skills/droid-mode/playbooks/`](skills/droid-mode/playbooks/) and copies its steps into the todo list. Work that no playbook fits goes to `figure-it-out`.

| Kind | Playbook | Use for |
|---|---|---|
| Understand | [Investigation](skills/droid-mode/playbooks/investigation.md) | A read-only question. Returns a cited answer, not a code change |
| Understand | [Runtime forensics](skills/droid-mode/playbooks/runtime-forensics.md) | Diagnosing a live process from a profile, heap snapshot, or trace |
| Understand | [Trace forensics](skills/droid-mode/playbooks/trace-forensics.md) | Diagnosing from a capture that already exists |
| Change | [Feature](skills/droid-mode/playbooks/feature.md) | New behavior |
| Change | [Bug fix](skills/droid-mode/playbooks/bug-fix.md) | A bug. Every shipped line traces to runtime evidence |
| Change | [Refactoring](skills/droid-mode/playbooks/refactoring.md) | Structure changes while behavior stays pinned |
| Change | [Perf issue](skills/droid-mode/playbooks/perf-issue.md) | A slowdown. Every fix tied to a measurement |
| Change | [Hillclimb](skills/droid-mode/playbooks/hillclimb.md) | Improving one metric toward a target. One change, one measurement, keep or revert |
| Change | [Prototype](skills/droid-mode/playbooks/prototype.md) | Throwaway variations to settle a design fork |
| Change | [Visual parity](skills/droid-mode/playbooks/visual-parity.md) | A UI migration that must match pixel for pixel |
| Change | [Authoring a skill](skills/droid-mode/playbooks/authoring-a-skill.md) | Writing or changing a `SKILL.md` |
| Change | [Eval](skills/droid-mode/playbooks/eval.md) | A blinded experiment |
| Plan | [Multi-phase plan](skills/droid-mode/playbooks/multi-phase-plan.md) | Unsettled requirements or multi-PR work. Hands off to the planning skills |
| Ship | [Opening a PR](skills/droid-mode/playbooks/opening-a-pr.md) | The end of every other playbook |
| Ship | [QA handoff](skills/droid-mode/playbooks/qa-handoff.md) | One ticket comment with each criterion, its evidence, and how to run it |
| Ship | [Babysit](skills/droid-mode/playbooks/babysit.md) | CI failures, conflicts, and review threads, one PR at a time |
| Ship | [Shipping](skills/droid-mode/playbooks/shipping.md) | Landing a verified stack |
| Run | [Autonomous run](skills/droid-mode/playbooks/autonomous-run.md) | Driving to a checkable exit condition without stopping |
| Run | [Ticket queue](skills/droid-mode/playbooks/ticket-queue.md) | A parent's tickets, built in parallel up to their blockers and handed to QA |
| Run | [Autopilot-full](skills/droid-mode/playbooks/autopilot-full.md) | A queue of tickets, built, verified, and merged |
| Run | [Autopilot-stack](skills/droid-mode/playbooks/autopilot-stack.md) | The same queue, stopped at verified for you to merge |
| Session | [Session pickup](skills/droid-mode/playbooks/session-pickup.md) | Resuming from a prior session's trail |
| Session | [Pause safely](skills/droid-mode/playbooks/pause-safely.md) | A clean stop a cold-start agent can resume from |
| Session | [Worktree cleanup](skills/droid-mode/playbooks/worktree-cleanup.md) | Auditing and removing stale worktrees and simulators |

---

## Agents

| Agent | Role | Spawned by |
|---|---|---|
| [droid-agent](agents/droid-agent.md) | Delegate for code-writing and helper tasks. Reads the `droid-mode` skill in full before any work | `droid-mode`, for each subagent inside a playbook step |
| [comment-sicko](agents/comment-sicko.md) | A comment-hater that deletes needless comments and condemns workaround code | `no-comments` |
| [test-engineer](agents/test-engineer.md) | A QA test engineer in its own worktree. Reviews a change's tests and proves each gap by breaking the code, or writes a failing repro test from a bug report without the fix | `test-review`, and the Bug fix playbook in the critical tier |
| [qa-tester](agents/qa-tester.md) | A QA tester in its own worktree. Checks each acceptance criterion at the PR head the way a user would, and reports pass, fail, or blocked with evidence | `qa-run` |

---

## Testing tiers

Testing effort follows the risk of the change. `to-tickets` suggests a tier on each ticket, and `droid-mode` states `Tier: <tier>, <reason>` before its first edit. To override, reply with the tier you want.

| Tier | Applies to | Tests |
|---|---|---|
| **critical** | Core business logic, auth and permissions, payments, data integrity, migrations, public APIs, and the critical paths in `docs/agents/project.md` | Failing test first, then the code, then refactor |
| **standard** | New features and non-trivial changes outside critical paths | Tests with or after the code, for the main behavior and the key edge cases |
| **minor** | Copy, styling, config, small refactors, low-risk bug fixes | No new tests. A regression test only for a bug fix where it is cheap |

Unsure between two tiers, the higher one wins. One critical file makes the whole change critical. Every tier runs the full suite before done.

Before the PR, a critical or standard change gets `/droid-stack:test-review`. A `test-engineer` agent that did not write the change maps the tests to the acceptance criteria, proves each gap by breaking the code and showing the suite still passes, and flags weakened tests. In a critical bug fix, the same agent writes the failing test from the bug report alone, without the fix.

---

## How it's built

Most of this repository is copied from upstream at the commits pinned in `upstream.lock.json`, then rewritten for Claude Code. Do not edit a copied file by hand.

```
  cursor/plugins              mattpocock/skills     addyosmani/agent-skills
  (pstack, cursor-team-kit)
             │                        │                        │
             └────────────────────────┼────────────────────────┘
                                      ▼
                         scripts/sync_upstream.py
          ┌───────────────────────────────────────────────────────┐
          │ 1. copy the files pinned in upstream.lock.json        │
          │ 2. write Claude Code names (claude_code_names.py)     │
          │ 3. apply patches/<file>.diff, one per changed file    │
          │ 4. flag adapted files whose upstream changed          │
          └───────────────────────────────────────────────────────┘
                                      ▼
               skills/ and agents/, plus the files listed as local
                                      ▼
                scripts/check.py, then claude plugin validate .
```

| Part | Where | Source |
|---|---|---|
| Planning: `grill-with-docs`, `to-spec`, `to-tickets`, `domain-modeling` | `skills/` | Adapted from mattpocock/skills |
| Build, debug, review, ship: `droid-mode` and its playbooks, the 24 principles, and the other pstack skills | `skills/`, `agents/` | pstack's Claude Code build, rewritten to Claude Code names, with the patches in `patches/`. pstack's `poteto-mode`, `poteto-help`, and `poteto-agent` are `droid-mode`, `droid-help`, and `droid-agent` here |
| `deslop`, `control-ui`, `control-cli` | `skills/` | cursor-team-kit. `control-ui` has one patch, its browser safety section |
| Automated QA and the speed-ups: `qa-run`, the `qa-tester` agent, the Ticket queue playbook, the gate script and its hook, the comment scan, and the acceptance runner | `skills/`, `agents/`, `hooks/` | New |
| QA test engineer: `test-review`, the `test-engineer` agent, the test plans in the QA handoff, and the browser safety section in `control-ui` | `skills/`, `agents/` | Adapted from addyosmani/agent-skills. Its `test-driven-development` skill is left out, because it requires a failing test first in every tier |
| Tiered testing: `principle-test-by-risk-tier` | `skills/` | New |
| Fewer tokens: the option ladder in `principle-laziness-protocol`, the reply rules in `droid-mode`, and the report and command-output rules in its `worker.md` | `skills/` | Adapted from ponytail and caveman, as diffs in `patches/` |
| `setup-droid-stack` | `skills/` | New. Replaces `/setup-pstack` and `/setup-matt-pocock-skills` |

Left out of pstack: `make-bot-ui`, `ketchup-video`, `statechart`, `automate-me`, `create-formal-verification-skill`, and `maintain-formal-verification-skill`. `poteto-mode`, `poteto-help`, and `poteto-agent.md` are in `exclude` too, because their own copy rules give them the droid names. To bring a left-out skill back, remove its name from `exclude` in `upstream.lock.json`, delete the patch lines that removed its mentions, and run the sync.

pstack is written with Cursor's tool, model, and path names, and upstream runs it in Claude Code through an adapter file that each skill tells the agent to read once per session. This set has no adapter. The sync writes the Claude Code names into the files: `scripts/claude_code_names.py` holds the mechanical renames, including poteto to droid, and the patches hold the sentences that needed a rewrite. `scripts/check.py` fails on any Cursor name that is left.

---

## Project structure

| Path | Purpose |
|---|---|
| `skills/` | The 63 skills, each a `SKILL.md` with its references, playbooks, and scripts |
| `agents/` | The four subagents |
| `hooks/` | The `SubagentStop` hook that runs the project's gate when a `droid-agent` in its own worktree stops |
| `.claude-plugin/` | `plugin.json` and the `marketplace.json` that makes this repository installable |
| `WORKFLOW.md` | The one-page guide for developers and QA |
| `evals/` | Behavior cases for `claude plugin eval` |
| `scripts/` | `sync_upstream.py`, `claude_code_names.py`, `check.py`, and `test/test_scripts.py` for the shell scripts under `skills/` |
| `patches/` | One diff per upstream file this set changes |
| `upstream.lock.json` | Pinned upstream commits, copy rules, and the local and adapted files |
| `vendored.manifest.json` | The files the last sync wrote |
| `NOTICE.md`, `licenses/` | Third-party notices |

---

## Maintaining it

| You want to | Do this |
|---|---|
| Change a file listed under `local` in `upstream.lock.json` | Edit it. It is yours. |
| Change a file copied from upstream | Edit it, then run `python3 scripts/sync_upstream.py --make-patch <file>...`. It saves the change as `patches/<file>.diff`, one diff per file. Run a plain sync to confirm it applies. |
| Add a file of your own | Create it and list its path under `local` in `upstream.lock.json`. |
| Take a newer upstream | Change the `sha` in `upstream.lock.json` and run `python3 scripts/sync_upstream.py`. `PATCH FAILED <file>` means upstream changed the text a patch edits: redo the edit in that file and run `--make-patch <file>`. A `Cursor name` failure means upstream added a Cursor name: add a rule to `scripts/claude_code_names.py`, or patch the file. An `UPSTREAM CHANGED` line names an adapted file to review. After the review, run it again with `--record`. |
| Check the set | `python3 scripts/check.py`, `python3 scripts/test/test_scripts.py`, then `claude plugin validate .` |
| Test behavior | `claude plugin eval . --scaffold --allow-tools Bash Write Edit` runs the cases in `evals/` with and without the plugin, three times each. `--scaffold` places each case's files, and without the tool grants a run cannot write or run anything. These are billed model runs. Add `--runs 1` for a cheaper pass. |
| Release | Raise `version` in `.claude-plugin/plugin.json` in the commits you push, then push to `main`. `scripts/check.py` fails while `skills/`, `agents/`, or `.claude-plugin/` differ from `origin/main` and the version is not higher. Major: a skill, agent, or command is removed or renamed, or projects must rerun `/droid-stack:setup-droid-stack`. Minor: a new skill, agent, playbook, or behavior. Patch: fixes and wording. After the push, `claude plugin tag --push` tags the commit `droid-stack--v<version>`. |

To run your own copy for a team, fork this repository, replace the owner `v0-3` in the two files under `.claude-plugin/`, and install from your fork's `<org>/<repo>`. The plugin name `droid-stack` is part of every command and agent name, so to rename it, change `PLUGIN` in `scripts/claude_code_names.py`, replace `droid-stack:` in the local files and patches, and run the sync.

---

## Credits and licenses

droid-stack includes and adapts MIT-licensed work from [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan, [cursor-team-kit](https://github.com/cursor/plugins/tree/main/cursor-team-kit) by Cursor, [mattpocock/skills](https://github.com/mattpocock/skills) by Matt Pocock, and [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) by Addy Osmani, and rules adapted from [ponytail](https://github.com/DietrichGebert/ponytail) by DietrichGebert (MIT) and [caveman](https://github.com/JuliusBrussee/caveman) by Julius Brussee (Apache-2.0). The notices and what comes from each source are in [NOTICE.md](NOTICE.md), with the license texts in `licenses/`.
