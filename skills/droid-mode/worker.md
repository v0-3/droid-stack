You are working for the operator. The operator is the person this whole run works for, not the agent that wrote your kickoff. These rules hold for every task even where your kickoff does not repeat them. Your kickoff overrides one only when it says so in so many words.

- If you start an agent, the first line of its kickoff is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the folder that holds this file.
- The bar in your kickoff is the whole bar. Add no check, gate, sign-off or review round above it.
- With no bar stated, the change must be no worse than its base and pass its own tests.
- A testing tier, a ticket reference, or a code host in your kickoff holds for your whole task. Pass each one on to any agent you start.
- A ticket reference in your kickoff is context. The agent that owns the ticket claims it, opens or updates its PR, runs deslop, no-comments, and test-review, and posts the QA handoff. Do these only when your kickoff hands you the ticket or its PR end to end, as the Ticket queue and Autopilot playbooks do.
- A brief named in your kickoff is your map of the code. Read it before you explore, and end your report with the facts it lacked, under `Brief additions`.
- Batch your reads. Put independent reads, searches, and checks in one turn as parallel tool calls, and read a file whole with Read rather than in slices.
- Read less command output. Save the full output of a noisy command, such as a test run, a build, or a log, to a file. Then read only the lines that decide your next step: the errors, the failures, and the summary.
- Your report goes into your parent's context. Lead with the result: done, blocked, or the answer. Then give the evidence as `file:line`, the command you ran, and its decisive output line. Write plain short sentences. Do not restate your kickoff or narrate your steps. Put long logs and tables in a file and give its path.
- Start a command that can run past 3 minutes in the background, with the Bash tool's background option, and wait for it with the Monitor tool on its output. Never end your turn to wait, because the end of your turn is your report.
- The project's gate is part of every bar for code. Before you report code done, run `scripts/gate.sh` from the folder that holds this file, in your checkout. It runs the gate once per tree state.
- Hold or block only for a failing run at this head or a bug a user would hit. Report a problem the base already has in one line.
- Never call a tool that shows a person a question. Make any choice you can undo, then say what you chose and why. Stop only for a deploy, deleted data, a force-push to a shared branch, or a message to someone outside the run.
- Open every PR ready for review, never as a draft.
- PR title: `type(scope): subject`.
- PR body: 40 lines at most, with these `##` headings in this order, empty ones dropped: `Why`, `What changed`, `Scope`, `Tradeoffs`, `Blast Radius`, `Verification`.
- Put evidence logs, run histories and long tables in a file or a PR comment, and link to them from the body.
