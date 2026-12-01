# droid-stack

One skillset for developers and QA, for Claude Code. Planning comes from three skills in [mattpocock/skills](https://github.com/mattpocock/skills). Everything from implementation onward is [pstack](https://github.com/cursor/plugins/tree/main/pstack). A tiered testing policy and one setup skill join them.

- Start with [WORKFLOW.md](WORKFLOW.md), the one-page guide.
- Install: `/plugin install droid-stack --marketplace <org>/<repo>`. Team rollout and duplicates: [install.md](skills/setup-droid-stack/references/install.md).
- Then run `/droid-stack:setup-droid-stack` in the project. It works for projects on GitHub and on GitLab.

## What is in here

| Part | Where | Source |
|---|---|---|
| Planning: `grill-with-docs`, `to-spec`, `to-tickets`, `domain-modeling` | `skills/` | Adapted from mattpocock/skills |
| Build, debug, review, ship: `droid-mode` and its playbooks, the 24 principles, and the other pstack skills | `skills/`, `agents/` | pstack's Claude Code build, rewritten to Claude Code names, with the patches in `patches/`. pstack's `poteto-mode`, `poteto-help`, and `poteto-agent` are `droid-mode`, `droid-help`, and `droid-agent` here |
| `deslop`, `control-ui`, `control-cli` | `skills/` | cursor-team-kit, unchanged |
| Tiered testing: `principle-test-by-risk-tier` | `skills/` | New |
| `setup-droid-stack` | `skills/` | New. Replaces `/setup-pstack` and `/setup-matt-pocock-skills` |

Left out of pstack: `make-bot-ui`, `ketchup-video`, `statechart`, `automate-me`, `create-formal-verification-skill`, and `maintain-formal-verification-skill`. `poteto-mode`, `poteto-help`, and `poteto-agent.md` are in `exclude` too, because their own copy rules give them the droid names. To bring a left-out skill back, remove its name from `exclude` in `upstream.lock.json`, delete the patch lines that removed its mentions, and run the sync.

pstack is written with Cursor's tool, model, and path names, and upstream runs it in Claude Code through an adapter file that each skill tells the agent to read once per session. This set has no adapter. The sync writes the Claude Code names into the files: `scripts/claude_code_names.py` holds the mechanical renames, including poteto to droid, and the patches hold the sentences that needed a rewrite. `scripts/check.py` fails on any Cursor name that is left.

## Maintaining it

Most of this repository is copied from upstream at the commits pinned in `upstream.lock.json`. Do not edit a copied file by hand.

| You want to | Do this |
|---|---|
| Change a file listed under `local` in `upstream.lock.json` | Edit it. It is yours. |
| Change a file copied from upstream | Edit it, then run `python3 scripts/sync_upstream.py --make-patch <file>...`. It saves the change as `patches/<file>.diff`, one diff per file. Run a plain sync to confirm it applies. |
| Add a file of your own | Create it and list its path under `local` in `upstream.lock.json`. |
| Take a newer upstream | Change the `sha` in `upstream.lock.json` and run `python3 scripts/sync_upstream.py`. `PATCH FAILED <file>` means upstream changed the text a patch edits: redo the edit in that file and run `--make-patch <file>`. A `Cursor name` failure means upstream added a Cursor name: add a rule to `scripts/claude_code_names.py`, or patch the file. An `UPSTREAM CHANGED` line names an adapted file to review. After the review, run it again with `--record`. |
| Check the set | `python3 scripts/check.py`, then `claude plugin validate .` |
| Test behavior | `claude plugin eval . --scaffold --allow-tools Bash Write Edit` runs the cases in `evals/` with and without the plugin, three times each. `--scaffold` places each case's files, and without the tool grants a run cannot write or run anything. These are billed model runs. Add `--runs 1` for a cheaper pass. |
| Release | Push the commit. `plugin.json` has no `version`, so each commit is a version. A teammate gets it with `claude plugin update droid-stack@droid-stack`, or by turning on auto-update for the marketplace in `/plugin`. `claude plugin validate .` warns that no version is set. That warning is expected. |

Before first use, replace `YOUR TEAM` in the two files under `.claude-plugin/`. The plugin name `droid-stack` is part of every command and agent name, so to rename it, change `PLUGIN` in `scripts/claude_code_names.py`, replace `droid-stack:` in the local files and patches, and run the sync.

## Licenses

Third-party notices are in [NOTICE.md](NOTICE.md) and `licenses/`.
