### QA handoff

**You own the evidence a tester starts from. One comment on the ticket lets QA verify the change without reading the diff.** Runs after **Opening a PR** when the work came from a ticket. Under an Autopilot playbook it waits for the PR's verified head, because that PR opens before the code is ready. No ticket, no handoff. This playbook never merges, and the PR merges only after QA passes.

1. Check every acceptance criterion on the real artifact (the **prove-it-works** principle skill). Mark each `pass` with a pointer to its evidence, or `unproven` with the reason. Unproven is not a pass. A criterion the change fails goes back to the build playbook, not to QA.
2. Post one comment on the ticket per `docs/agents/issue-tracker.md`. It holds the PR link, the tier and the tests it produced, one line per criterion with its result and evidence, how to run the change (the feature's entry in the project's `verify-*` skill when one exists, else the exact commands), and what was not checked. Put long logs in a file or a PR comment and link them.
3. Tick the criteria that passed in the ticket body. If the build changed the tier, update the ticket's `## Tier` section and its tier label with the tracker's Tier operation. Apply the ready-for-qa label from `docs/agents/project.md` and remove ready-for-agent. Leave closing the ticket to the merge.
4. A user-facing feature that the `verify-*` skill's feature map lacks is a gap. Name it in the reply for `/maintain-verification-skill`. Do not edit the map here.

**Reply:** the ticket, the PR, the tier, the criteria with pass or unproven, and what QA should look at first.
