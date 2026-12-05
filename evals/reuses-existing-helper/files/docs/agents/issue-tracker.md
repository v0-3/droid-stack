# Issue tracker: Local Markdown

Issues and specs for this repo live as markdown files in `.scratch/`.

## Conventions

- One feature per directory: `.scratch/<feature-slug>/`
- The spec is `.scratch/<feature-slug>/spec.md`
- Implementation issues are one file per ticket at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`, never a single combined tickets file
- A ticket's state is a `Status:` line near the top of its file: `ready-for-agent`, `claimed`, `ready-for-qa`, or `done`
- Comments and conversation history append to the bottom of the file under a `## Comments` heading
- These files are the tracker, so every session must see one copy. Read and write them in the checkout the session started in, never in a worktree's copy

## When a skill says "publish to the issue tracker"

Create a new file under `.scratch/<feature-slug>/` (creating the directory if needed).

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user will normally pass the path or the issue number directly.

## Droid-stack operations

- **List a parent's tickets**: the parent is a feature folder, named by its `spec.md` path, the folder's path, or the folder's name. Its tickets are the files in `.scratch/<feature-slug>/issues/`, in number order.
- **Blocking**: the ticket's `## Blocked by` section lists ticket numbers. A ticket is unblocked when every file it lists is `done`.
- **Start a ticket**: a ticket can start when every blocker is `done` or `ready-for-qa`. Set `Status: claimed`, and save before any work.
- **Tier**: the ticket's `## Tier` section. Edit it in place when the tier changes.
- **Link the PR**: name the ticket file's path in the PR body.
- **QA handoff**: append the comment under `## Comments` and set `Status: ready-for-qa`.
- **Tick a criterion**: change only its checkbox.
- **Close**: set `Status: done` when the PR merges. No merge hook does this. When you read a ticket that is `ready-for-qa`, check the PR that its handoff comment links, and set `done` if that PR merged.
