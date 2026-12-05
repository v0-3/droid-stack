---
name: qa-run
description: "Automated QA on a ticket that is ready for QA. A tester agent that did not write the change checks every acceptance criterion at the PR head the way a user would. Then this skill posts the result on the ticket, signs off at the tiers the project allows, and sends a failed ticket back. Use for /droid-stack:qa-run <ticket>, and at the end of droid-mode's QA handoff."
disable-model-invocation: true
---

# QA run

A skill named in this file is a folder beside this one. Read `../<name>/SKILL.md` and follow it. A principle is `../principle-<name>/SKILL.md`.

A tester that did not write the change checks each acceptance criterion on the real app. A criterion passes only on evidence from a run at the PR head. This skill never changes code and never merges.

## Inputs

- **Ticket.** Fetch it with its comments per `docs/agents/issue-tracker.md`. The latest QA handoff comment gives the PR, the tier, each criterion's check and the command that reruns it, how to run the change, and the test plans. With no handoff comment the ticket is not ready. Say so and stop.
- **Head.** The PR's current head commit, from `gh pr view <pr> --json headRefOid`, or `glab mr view <mr>` when `docs/agents/project.md` names GitLab as the code host.
- **Project.** From `docs/agents/project.md`, the commands, the acceptance folder, the verification skill, and the tiers that automated QA signs off. With no sign-off line, it signs off no tier.

## Steps

1. Spawn `Agent` with `subagent_type: "droid-stack:qa-tester"`. The kickoff's first line is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the **droid-mode** skill's folder. Then give the ticket reference, the PR and its head commit, the tier, the code host, the criteria verbatim, the handoff comment, the acceptance folder, the verification skill's path or `none`, the absolute path of this skill's `scripts/acceptance.sh`, an evidence folder at `.audit/qa-<ticket>/` in this checkout, as an absolute path, and the brief's path when the caller names one. Take the model from the `swarm workers` line per the Subagents section of the **droid-mode** skill, because verification runs there. Do not restate the agent's rules.
2. Judge the report. You own it. A `pass` needs evidence from a run at the head, a command and its output or a file in the evidence folder. A `fail` needs the steps, what the tester saw, and what the criterion requires. When a result lacks either, rerun the tester once with the gap named. Report a second such result as `blocked`.
3. Post one comment on the ticket per `docs/agents/issue-tracker.md`, headed `## Automated QA`. It holds the head commit, one line per criterion with its result and evidence, and what a person still has to check. Put long logs in a PR comment and link them.
4. Move the ticket.
   - **A criterion failed.** Untick it in the ticket body, and move the label from ready-for-qa back to ready-for-agent. The next `/droid-stack:droid-mode <ticket>` continues on the same PR.
   - **Every criterion passed, at a tier that automated QA signs off.** End the comment with `QA pass.` That is the pass that lets the PR land. Leave the labels as they are.
   - **Otherwise.** End the comment with what a person must check, blocked criteria first, and leave the ticket ready for QA.

## Output

The ticket, the PR and its head, each criterion with pass, fail, or blocked, and where the ticket went.
