### QA handoff

**You own the evidence a tester starts from. One comment on the ticket lets QA verify the change without reading the diff.** Runs after **Opening a PR** when the work came from a ticket. Under an Autopilot playbook it waits for the PR's verified head, because that PR opens before the code is ready. No ticket, no handoff. This playbook never merges, and the PR merges only after QA passes, which the **qa-run** skill can give at the tiers the project allows.

1. Give every acceptance criterion a result at the PR head. A test in the suite counts as rerun when `scripts/gate.sh` passes at the PR head, which it skips when the gate already passed at that tree. Run the ticket's checks in the acceptance folder once, with the **qa-run** skill's `scripts/acceptance.sh <folder> <ticket>`. Evidence this run already took on the real artifact still counts when the code it ran has not changed since, apart from tests and comments. Check every other criterion on the real artifact (the **prove-it-works** principle skill). Mark each `pass` with a pointer to its evidence, or `unproven` with the reason. Unproven is not a pass. A criterion the change fails goes back to the build playbook, not to QA.
2. Post one comment on the ticket per `docs/agents/issue-tracker.md`. It holds the PR link, the tier and the tests it produced, the Test review block from the **test-review** skill when one ran, one line per criterion with its result, its evidence, and the committed check that covers it with the command that reruns it, or `manual`, how to run the change (the feature's entry in the project's `verify-*` skill when one exists, else the exact commands), and what was not checked. Put long logs in a file or a PR comment and link them.
   Each criterion that is `unproven`, or that no automated test covers, gets a test plan in the comment. Its steps drive the real app the way a user does, with the `verify-*` skill's selectors and commands when it has them:

   ```markdown
   #### Test plan: <criterion>
   Setup: <starting state, data, and the URL or command>
   1. <action>. Expect: <what the user sees>. Check: <console, network, stored value, or exit code>.
   Pass when: <the end state that proves the criterion>.
   ```
3. Tick the criteria that passed in the ticket body. If the build changed the tier, update the ticket's `## Tier` section and its tier label with the tracker's Tier operation. Apply the ready-for-qa label from `docs/agents/project.md` and remove ready-for-agent. Leave closing the ticket to the merge.
4. A user-facing feature that the `verify-*` skill's feature map lacks is a gap. Name it in the reply for `/maintain-verification-skill`. Do not edit the map here.
5. Run the **qa-run** skill on the ticket when its tier is on the `Automated QA runs on` line in `docs/agents/project.md`, and on every tier when the file has no such line. Skip it when the operator said people do QA on this run. Under an Autopilot playbook skip it, because the swarm's live lane already drove the change. A ticket that qa-run skips waits in ready for QA for a person.

**Reply:** the ticket, the PR, the tier, the criteria with pass or unproven, the automated QA result or why it did not run, and what a person should look at first.
