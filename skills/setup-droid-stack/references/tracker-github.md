# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues. Use the `gh` CLI for all operations.

## Conventions

- **Create an issue**: `gh issue create --title "..." --body "..."`. Use a heredoc for multi-line bodies.
- **Read an issue**: `gh issue view <number> --json number,title,body,labels,comments`.
- **List issues**: `gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'` with appropriate `--label` and `--state` filters.
- **Make an issue a sub-issue of a parent**: `gh issue create --parent <parent> ...`, or `gh issue edit <parent> --add-sub-issue <child>` afterwards (`gh` 2.94+). Older `gh`: `gh api --method POST repos/<owner>/<repo>/issues/<parent>/sub_issues -F sub_issue_id=<child-db-id>` (database id, as in **Blocking** below). Without sub-issues, put `Part of #<parent>` at the top of the child body.
- **Blocking**: GitHub's **native issue dependencies**, the canonical, UI-visible representation. Add an edge with `gh issue create --blocked-by <n>,<n> ...` or `gh issue edit <child> --add-blocked-by <blocker>` (`gh` 2.94+). Older `gh`: `gh api --method POST repos/<owner>/<repo>/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`, where `<blocker-db-id>` is the blocker's numeric **database id** (`gh api repos/<owner>/<repo>/issues/<n> --jq .id`, _not_ the `#number` or `node_id`). Where dependencies aren't available, fall back to a `Blocked by: #<n>, #<n>` line at the top of the child body. A ticket is unblocked when every blocker is closed.
- **Count open blockers**: `gh api repos/<owner>/<repo>/issues/<n> --jq .issue_dependencies_summary.blocked_by` (open blockers only; 0 means startable). `gh issue view <n> --json blockedBy` also lists closed blockers, so filter it: `--jq '[.blockedBy.nodes[] | select(.state == "OPEN")] | length'`.
- **Comment on an issue**: `gh issue comment <number> --body "..."`
- **Apply / remove labels**: `gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- **Close**: post the explanation with `gh issue comment <number> --body "..."`, then `gh issue close <number>`. On an already-closed issue, `gh issue close --comment` drops the comment and still exits 0.

Infer the repo from `git remote -v`; `gh` does this automatically when run inside a clone.

File issues only into this project's repo. In a fork, `gh` can default to the upstream parent, so before the first `gh issue create` of a session, check the target with `gh repo view --json nameWithOwner` and confirm it with the user if it is not their repo.

## When a skill says "publish to the issue tracker"

Create a GitHub issue.

## When a skill says "fetch the relevant ticket"

Read it as in **Read an issue** above.

## Droid-stack operations

Label strings come from the table in `docs/agents/project.md`.

- **List a parent's tickets**: `gh issue view <parent> --json subIssues --jq '.subIssues.nodes[] | {number, title, state}'`. When `gh` rejects the `subIssues` field: `gh api repos/<owner>/<repo>/issues/<parent>/sub_issues --jq '.[] | {number, title, state}'`. Without sub-issues, `gh issue list --state all --search '"Part of #<parent>" in:body' --json number,title,state,body`, and keep the issues whose body starts with that line.
- **Start a ticket**: a ticket can start when every blocker is closed, or is still open and carries the ready-for-qa label (see **Count open blockers**). Then `gh issue edit <n> --add-assignee @me`.
- **Tier**: `gh issue edit <n> --add-label "<tier label>"`. One tier label per ticket. Remove the old one when the tier changes.
- **Link the PR**: end the PR body with `Closes #<n>`, so the merge closes the ticket.
- **QA handoff**: `gh issue comment <n> --body-file <file>`, then `gh issue edit <n> --add-label "<ready-for-qa label>" --remove-label "<ready-for-agent label>"`.
- **Tick a criterion**: change only its checkbox in the body, with `gh issue edit <n> --body-file <file>`.
