# Install, share, and remove duplicates

`<org>/<repo>` is where your team hosts this repository. The plugin name is `team-stack`. It targets Claude Code.

The short form `<org>/<repo>` always means github.com. If this repository lives on GitLab or another git host, use its full git URL in every command below, such as `https://gitlab.example.com/team/team-stack.git`.

| Goal | Command |
|---|---|
| Install for yourself | Inside a session: `/plugin install team-stack --marketplace <org>/<repo>` (Claude Code 2.1.275 or later). From a shell: `claude plugin marketplace add <org>/<repo>`, then `claude plugin install team-stack@team-stack`. |
| Register it for everyone in this project | `claude plugin marketplace add <org>/<repo> --scope project`, then commit the `.claude/settings.json` it writes. Teammates get the marketplace when they trust the folder. |
| Confirm the skills loaded | `claude plugin details team-stack`. Its component inventory lists the skills and their projected token cost. |
| Update | `claude plugin update team-stack@team-stack`, or turn on auto-update for the marketplace in `/plugin`. |

Every command takes the plugin prefix: `/team-stack:poteto-mode`, `/team-stack:to-tickets`. Five skills also load from plain words: `setup-team-stack`, `domain-modeling`, `deslop`, `control-ui`, and `control-cli`. The rest are slash-only.

A private repository needs git credentials already stored on the machine, for example through `gh auth login` and `gh auth setup-git`.

## Remove duplicates

team-stack already contains pstack, the planning skills, and `deslop`, `control-ui`, and `control-cli`. A second copy of `poteto-mode` or `to-tickets` gives contradictory instructions. Remove each copy that the doctor reports as `duplicate`. A plugin that is installed but disabled is not a copy, and the doctor does not report it.

| Copy | Remove with |
|---|---|
| The `pstack` plugin | `claude plugin uninstall pstack@cursor-plugins` |
| The `mattpocock-skills` plugin | `claude plugin uninstall mattpocock-skills@claude-plugins-official` |
| Skill folders copied by `npx skills add` or by hand | Delete the folder the doctor names, under `.claude/skills/` or `~/.claude/skills/`. |
