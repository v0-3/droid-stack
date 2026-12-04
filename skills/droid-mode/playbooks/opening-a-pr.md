### Opening a PR

Invoked at the end of every other playbook.

At the critical or standard tier, run the **test-review** skill on the finished diff and fix what it accepts. A PR that opens early, as under an Autopilot playbook, runs it once the code is finished, with the **deslop** and `/no-comments` passes. The minor tier skips it.

Work from a git worktree off trunk, and keep unrelated work out of it. Rebase into small, landable commits. Run the **deslop** skill over the diff before commit.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

Work that came from a ticket: `## Why` names the ticket, `## Verification` gives the tier and one line per acceptance criterion with its result, and the body ends with the closing reference from `docs/agents/issue-tracker.md`. A ticket that already has a PR gets the new commits on that PR, not a second one. After the PR opens or takes the new commits, run **QA handoff**.

Stack follow-ups by base branch. Open PRs ready, with `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository. Opening a PR does not start a babysit.
