# Install, share, and remove duplicates

droid-stack is published at `v0-3/droid-stack` on github.com. The plugin name is `droid-stack`. It targets Claude Code.

To install a fork instead, use the fork's `<org>/<repo>` in place of `v0-3/droid-stack` in every command below. The short form always means github.com. For a fork on GitLab or another git host, use its full git URL, such as `https://gitlab.example.com/team/droid-stack.git`.

| Goal | Command |
|---|---|
| Install for yourself | Inside a session: `/plugin install droid-stack --marketplace v0-3/droid-stack` (Claude Code 2.1.275 or later). From a shell: `claude plugin marketplace add v0-3/droid-stack`, then `claude plugin install droid-stack@droid-stack`. |
| Register it for everyone in this project | `claude plugin marketplace add v0-3/droid-stack --scope project`, then commit the `.claude/settings.json` it writes. Teammates get the marketplace when they trust the folder. |
| Confirm the skills loaded | `claude plugin details droid-stack`. Its component inventory lists the skills and their projected token cost. |
| Update | `claude plugin update droid-stack@droid-stack`, or turn on auto-update for the marketplace in `/plugin`. |

Every command takes the plugin prefix: `/droid-stack:droid-mode`, `/droid-stack:to-tickets`. Five skills also load from plain words: `setup-droid-stack`, `domain-modeling`, `deslop`, `control-ui`, and `control-cli`. The rest are slash-only.

A private fork needs git credentials already stored on the machine, for example through `gh auth login` and `gh auth setup-git`.

## Remove duplicates

droid-stack already contains pstack, the planning skills, and `deslop`, `control-ui`, and `control-cli`. A second copy of `droid-mode` (pstack calls it `poteto-mode`) or `to-tickets` gives contradictory instructions. Remove each copy that the doctor reports as `duplicate`. A plugin that is installed but disabled is not a copy, and the doctor does not report it.

| Copy | Remove with |
|---|---|
| The `pstack` plugin | `claude plugin uninstall pstack@cursor-plugins` |
| This set under its old name, `team-stack` | `claude plugin uninstall team-stack@team-stack` |
| The `mattpocock-skills` plugin | `claude plugin uninstall mattpocock-skills@claude-plugins-official` |
| Skill folders copied by `npx skills add` or by hand | Delete the folder the doctor names, under `.claude/skills/` or `~/.claude/skills/`. |

## Conflicts

A skill that requires a failing test first for every change overrides the testing tiers, because it loads on its own whenever code changes. The doctor reports each one as `conflict`. droid-stack's `test-review` skill and `test-engineer` agent already carry the test-engineer role from addyosmani's `agent-skills`, adapted to the tiers.

| Conflict | Remove with |
|---|---|
| addyosmani's `agent-skills` plugin | `claude plugin disable agent-skills@addy-agent-skills`, or `claude plugin uninstall agent-skills@addy-agent-skills` |
| Another plugin the doctor names | `claude plugin disable <id>`, with the id the doctor prints |
| A skill folder the doctor names | Delete the folder, under `.claude/skills/` or `~/.claude/skills/`. |
