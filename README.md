# team-stack

One skillset for developers and QA. Planning comes from three skills in [mattpocock/skills](https://github.com/mattpocock/skills). Everything from implementation onward is [pstack](https://github.com/cursor/plugins/tree/main/pstack). A tiered testing policy and one setup skill join them.

- Start with [WORKFLOW.md](WORKFLOW.md), the one-page guide.
- Install in Claude Code: `/plugin install team-stack --marketplace <org>/<repo>`. Cursor and team rollout: [install.md](skills/setup-team-stack/references/install.md).
- Then run `/setup-team-stack` in the project.

## What is in here

| Part | Where | Source |
|---|---|---|
| Planning: `grill-with-docs`, `to-spec`, `to-tickets`, `domain-modeling` | `skills/` | Adapted from mattpocock/skills |
| Build, debug, review, ship: `poteto-mode` and its playbooks, the 24 principles, and the other pstack skills | `skills/`, `agents/` | pstack, with the patches in `patches/` |
| `deslop`, `control-ui`, `control-cli` | `skills/` | cursor-team-kit, unchanged |
| Tiered testing: `principle-test-by-risk-tier` | `skills/` | New |
| `setup-team-stack` | `skills/` | New. Replaces `/setup-pstack` and `/setup-matt-pocock-skills` |

## Maintaining it

Most of this repository is copied from upstream at the commits pinned in `upstream.lock.json`. Do not edit a copied file by hand.

| You want to | Do this |
|---|---|
| Change a file listed under `local` in `upstream.lock.json` | Edit it. It is yours. |
| Change a file copied from upstream | Edit it, save the change as a diff in `patches/`, and run the sync to confirm it applies. |
| Take a newer upstream | Change the `sha` in `upstream.lock.json` and run `python3 scripts/sync_upstream.py`. A patch whose context moved fails by name. An `UPSTREAM CHANGED` line names an adapted file to review. After the review, run it again with `--record`. |
| Check the set | `python3 scripts/check.py`. It checks names, links, skill references, and that nothing points at a skill this set does not ship. |
| Test behavior | `claude plugin eval .` runs the cases in `evals/` with and without the plugin. These are billed model runs. |
| Release | Raise `version` in the three `plugin.json` files. Installs update only when the version changes. |

Before first use, replace `YOUR TEAM` in the five manifest files, and rename the plugin if you want another name than `team-stack`.

## Licenses

Third-party notices are in [NOTICE.md](NOTICE.md) and `licenses/`.
