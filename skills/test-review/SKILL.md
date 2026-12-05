---
name: test-review
description: "QA review of a change's tests. Scans the diff for weakened tests, spawns the test-engineer agent to map tests to the acceptance criteria and prove each gap by breaking the behavior, then fixes the accepted gaps. Use for /droid-stack:test-review, before opening a PR at critical or standard tier, or when QA wants to see which criteria have automated tests."
disable-model-invocation: true
---

# Test review

A skill named in this file is a folder beside this one. Read `../<name>/SKILL.md` and follow it. A principle is `../principle-<name>/SKILL.md`.

A test engineer who did not write the change checks its tests. A gap counts only when breaking the behavior leaves the suite green. Coverage percentage is never the goal.

## Scope

- The caller's diff. Otherwise the branch from its merge base with the base branch, default `main`, through the working tree.
- A PR or merge request: its base and head. Fetch the head without checking it out, with `git fetch origin pull/<n>/head` on GitHub or `git fetch origin merge-requests/<n>/head` on GitLab. The code host is in `docs/agents/project.md`.
- A ticket: fetch it per `docs/agents/issue-tracker.md`. Its QA handoff comment links the PR.

The inputs:

- **Tier.** The caller's, else the ticket's `## Tier` section, else pick one per the **test-by-risk-tier** principle skill and state it on one line. At minor, stop with `Tier: minor, no test review`, unless the user typed this skill.
- **Criteria.** The ticket's acceptance criteria, verbatim. None without a ticket.
- **Commands.** From `docs/agents/project.md`.

## Steps

1. From the checkout, run `scripts/bar-guard.sh <base>` in this skill's folder for the working tree, or `scripts/bar-guard.sh <base> <head>` for a PR. Exit 1 lists the hits. Exit 2 is an error. Fix its cause before you go on.
2. Spawn `Agent` with `subagent_type: "droid-stack:test-engineer"`. The kickoff's first line is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the **droid-mode** skill's folder. Then give the mode `review`, the absolute paths of `../principle-test-behavior-not-implementation/SKILL.md` and `../principle-test-by-risk-tier/SKILL.md`, the checkout path, the base and head commits, whether the checkout has uncommitted work in scope, the tier, the criteria, the test commands, the bar-guard output, and the brief's path when the caller names one. Take the model from the `judgment and prose` line per the Subagents section of the **droid-mode** skill, and the effort one step below that line's, never below `medium`, because the probes carry the review. Do not restate the agent's rules.
3. Judge the report. You own it. Accept a proven gap when its probe breaks behavior that the criteria or the tier require a test to catch. Reject a probe that changes behavior the requirements leave open, a gap above the tier's bar, and a gap without its probe command and output. Accept a weakened test unless the ticket or spec changes that behavior on purpose. When gaps come back without probe output, rerun the agent once with that failure named. Report a second such report as open.
4. When you are building the change, fix what you accepted. Add each test at the level the report names, with the expected value taken from the requirement. Prove each one: apply the gap's probe edit, watch the new test fail, revert the edit, and watch it pass. Restore each weakened test, or keep it with one line on why the behavior changed. Under the **droid-mode** skill, delegate the tests to a `droid-agent` with the tier in its brief. Run the gate with `../droid-mode/scripts/gate.sh`, which skips when the delegate already passed it at this tree.
5. When you are reviewing someone else's PR, as QA or as a reviewer, fix nothing. Report.

## Output

The Test review block. The QA handoff copies it.

- The tier, the scope, and the bar-guard result.
- One line per criterion: the test that covers it, `manual`, or `none`.
- Each proven gap, fixed by the named test, or open with the reason.
- Each weakened test, restored, or kept with the reason.
- Each unproven gap, on one line.
