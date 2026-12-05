### Opening a PR

Invoked at the end of every other playbook.

Finish the code in this order, so each check sees the code that ships: the **deslop** skill, then `/no-comments`, then the build playbook's check on the real surface, then, at the critical or standard tier, the **test-review** skill with the fixes it accepts, then `scripts/gate.sh`. Skip a pass that already ran on this code, as when the build playbook ran it before verifying. Test-review adds only tests, so the evidence from the real surface still holds. When one of its new tests exposes a bug and the code changes, check the affected criteria again. A PR that opens early, as under an Autopilot playbook, runs this order once the code is finished. The minor tier skips test-review.

Work from a git worktree off trunk, and keep unrelated work out of it. Rebase into small, landable commits.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

Work that came from a ticket: `## Why` names the ticket, `## Verification` gives the tier and one line per acceptance criterion with its result, and the body ends with the closing reference from `docs/agents/issue-tracker.md`. A ticket that already has a PR gets the new commits on that PR, not a second one. After the PR opens or takes the new commits, run **QA handoff**.

Stack follow-ups by base branch. Open PRs ready, with `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository. Opening a PR does not start a babysit.
