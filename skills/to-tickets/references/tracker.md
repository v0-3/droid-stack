# Tracker

Where `to-spec` and `to-tickets` publish. Pick the tracker once per run. The first match wins:

1. The user names a tracker, or the repo's CLAUDE.md or AGENTS.md does, including through a `docs/agents/issue-tracker.md` it points to. Follow it. For a tracker this file doesn't cover, such as Jira or Linear, use the session's MCP tool or CLI for it and its native blocking link.
2. `gh repo view --json nameWithOwner,hasIssuesEnabled` succeeds with issues enabled: GitHub.
3. `glab repo view` succeeds: GitLab.
4. Otherwise: local files.

Before the first write, tell the user where it goes. On GitHub or GitLab that is the project path. In a fork, `gh` can default to the upstream parent, so confirm with the user when the target is not their repo.

## GitHub

Use `gh`. The native flags need `gh` 2.94 or later. Older `gh` uses the fallback lines.

- **Create**: `gh issue create --title "..." --body-file -` with a heredoc.
- **Read**: `gh issue view <n> --json number,title,body,comments`.
- **Blocked by**: `--blocked-by <n>,<n>` on create, or `gh issue edit <child> --add-blocked-by <n>`. Fallback: a `Blocked by: #<n>, #<n>` line at the top of the body.
- **Sub-issue**: `--parent <n>` on create, or `gh issue edit <parent> --add-sub-issue <child>`. Fallback: `Part of #<parent>` at the top of the body.

## GitLab

Use `glab`.

- **Create**: `glab issue create --title "..." --description-file -` with a heredoc.
- **Read**: `glab issue view <n> --comments`.
- **Blocked by**: post the quick action as a note, `glab issue note <child> --message "/blocked_by #<n>"`. Native blocking links need GitLab Premium or Ultimate. Fallback: a `Blocked by: #<n>, #<n>` line at the top of the description.
- **Sub-issue**: GitLab issues have none. Create the child with `--linked-issues <parent> --link-type relates_to` and put `Part of #<parent>` at the top of its description.

## Local

Markdown files under `.scratch/<feature-slug>/`. Create the directory if needed.

- **Spec**: `.scratch/<feature-slug>/spec.md`.
- **Tickets**: one file per ticket at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`. Never one combined file.
- **Read**: the file at the path the user passes.
