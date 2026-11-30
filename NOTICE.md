# Third-party notices

team-stack includes and adapts work from three MIT-licensed sources. The MIT license requires that the copyright notice and the permission notice stay with every copy, so keep this file and `licenses/` in any copy of this repository. The exact commits are pinned in `upstream.lock.json`.

| Source | Copyright | License text | What comes from it |
|---|---|---|---|
| [pstack](https://github.com/cursor/plugins/tree/main/pstack) | Copyright (c) 2026 Lauren Tan | `licenses/pstack-LICENSE` | Everything under `skills/` and `agents/` that is not listed below, and `docs/harness/claude-code.md`. `skills/setup-team-stack/references/models.md` is pstack's `setup-pstack` skill, steps 1 to 6. |
| [cursor-team-kit](https://github.com/cursor/plugins/tree/main/cursor-team-kit) | Copyright (c) 2026 Cursor | `licenses/cursor-team-kit-LICENSE` | `skills/deslop`, `skills/control-cli`, `skills/control-ui`, unchanged. |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Copyright (c) 2026 Matt Pocock | `licenses/mattpocock-skills-LICENSE` | `skills/grill-with-docs` (from `grill-with-docs` and `grilling`), `skills/domain-modeling`, `skills/to-spec`, `skills/to-tickets`, the tracker seeds in `skills/setup-team-stack/references/tracker-*.md`, and parts of `skills/setup-team-stack` (from `setup-matt-pocock-skills`). |

## Changes to upstream files

- Files copied from pstack and changed here: the diffs are in `patches/`, one file per concern.
- Files adapted from mattpocock/skills: rewritten to follow pstack's conventions and the stage split. `upstream.lock.json` lists each one under `adapted` with its upstream source.
- New here: `skills/principle-test-by-risk-tier`, `skills/setup-team-stack`, `skills/poteto-mode/playbooks/qa-handoff.md`, `WORKFLOW.md`, and `scripts/`.
