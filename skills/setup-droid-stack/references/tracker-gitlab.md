# Issue tracker: GitLab

Issues and specs for this repo live as GitLab issues. Use the [`glab`](https://gitlab.com/gitlab-org/cli) CLI for all operations.

## Conventions

- **Create an issue**: `glab issue create --title "..." --description "..."`. Use a heredoc for multi-line descriptions. Pass `--description -` to open an editor.
- **Read an issue**: `glab issue view <number> --comments`. Use `-F json` for machine-readable output.
- **List issues**: `glab issue list -O json` with appropriate `--label` filters.
- **Comment on an issue**: `glab issue note <number> --message "..."`. GitLab calls comments "notes".
- **Apply / remove labels**: `glab issue update <number> --label "..."` / `--unlabel "..."`. Multiple labels can be comma-separated or by repeating the flag.
- **Close**: `glab issue close <number>`. `glab issue close` does not accept a closing comment, so post the explanation first with `glab issue note <number> --message "..."`, then close.
- **Merge requests**: GitLab calls PRs "merge requests". Use `glab mr create`, `glab mr view`, `glab mr note`, etc., the same shape as `gh pr ...` with `mr` in place of `pr` and `note`/`--message` in place of `comment`/`--body`.

Infer the repo from `git remote -v`; `glab` does this automatically when run inside a clone.

## When a skill says "publish to the issue tracker"

Create a GitLab issue.

## When a skill says "fetch the relevant ticket"

Run `glab issue view <number> --comments`.

## Droid-stack operations

Label strings come from the table in `docs/agents/project.md`.

- **Parent**: put `Part of #<parent>` at the top of the description and link the two with `glab issue create --linked-issues <parent> --link-type relates_to`.
- **List a parent's tickets**: `glab api projects/:id/issues/<parent>/links` returns the linked issues. The tickets are the ones with `link_type` `relates_to` whose description starts with `Part of #<parent>`.
- **Blocking**: GitLab's native blocking link, added with the `/blocked_by #<n>` quick action posted as a note (`glab issue note <child> --message "/blocked_by #<blocker>"`). Native links need Premium or Ultimate. Elsewhere, put a `Blocked by: #<n>, #<n>` line at the top of the description. A ticket is unblocked when every blocker is closed.
- **Read blockers**: `glab api projects/:id/issues/<n>/links` returns the linked issues, each with a `link_type` and a `state`. An open blocker has `link_type` `is_blocked_by` and `state` `opened`. Without native links, read the `Blocked by` line and check each issue with `glab issue view <blocker>`.
- **Start a ticket**: a ticket can start when every blocker is closed, or is still open and carries the ready-for-qa label (see **Read blockers**). Then `glab issue update <n> --assignee @me`.
- **Tier**: `glab issue update <n> --label "<tier label>"`. One tier label per ticket. Remove the old one with `--unlabel` when the tier changes.
- **Link the MR**: end the MR description with `Closes #<n>`, so the merge closes the ticket.
- **QA handoff**: `glab issue note <n> --message "..."`, then `glab issue update <n> --label "<ready-for-qa label>" --unlabel "<ready-for-agent label>"`.
- **Tick a criterion**: change only its checkbox in the description, with `glab issue update <n> --description "..."`.
