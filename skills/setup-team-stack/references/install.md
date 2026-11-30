# Install, share, and remove duplicates

`<org>/<repo>` is where your team hosts this repository. The plugin name is `team-stack`.

## Claude Code

| Goal | Command |
|---|---|
| Install for yourself | `claude plugin marketplace add <org>/<repo>`, then `claude plugin install team-stack@team-stack`. On Claude Code 2.1.275 or later, one step inside a session: `/plugin install team-stack --marketplace <org>/<repo>` |
| Register it for everyone in this project | `claude plugin marketplace add <org>/<repo> --scope project`, then commit the `.claude/settings.json` it writes. Teammates get the marketplace when they trust the folder. |
| Confirm the skills loaded | `claude plugin details team-stack`. Its component inventory lists the skills. |
| Update | `claude plugin update team-stack@team-stack`, or turn on auto-update for the marketplace in `/plugin`. |

Commands take the plugin prefix: `/team-stack:poteto-mode`, `/team-stack:to-tickets`. A private repository needs git credentials already stored on the machine, for example through `gh auth login` and `gh auth setup-git`.

## Cursor

| Goal | Steps |
|---|---|
| Install for the team | An admin opens Dashboard, Plugins & MCPs, Add Marketplace, Import from Repo, pastes the repository URL, and sets `team-stack` to Default On or Required. |
| Install for yourself | Clone the repository to `~/.cursor/plugins/local/team-stack`, then reload the window. |
| Confirm the skills loaded | Open Customize. `setup-team-stack`, `domain-modeling`, `deslop`, `control-ui`, and `control-cli` appear under skills. The other 62 are slash-only, so type `/` and look for `poteto-mode`. |

Commands have no prefix: `/poteto-mode`, `/to-tickets`.

## Remove duplicates

team-stack already contains pstack, the three planning skills, and `deslop`, `control-ui`, and `control-cli`. A second copy of `poteto-mode` or `to-tickets` gives contradictory instructions, and `poteto-agent` may read the wrong copy. Remove each path that the doctor reports as `duplicate`:

| Copy | Remove with |
|---|---|
| The `pstack` plugin | Cursor: uninstall it in Customize. Claude Code: `claude plugin uninstall pstack@cursor-plugins`. |
| The `mattpocock-skills` plugin | `claude plugin uninstall mattpocock-skills@claude-plugins-official`, or the uninstall for the agent you use. |
| Skill folders copied by `npx skills add` or by hand | Delete the folder the doctor names. |

The `cursor-team-kit` plugin can stay. Its `deslop`, `control-ui`, and `control-cli` are the same files as the bundled ones.
