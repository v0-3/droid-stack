# Third-party notices

droid-stack includes and adapts work from four MIT-licensed sources. The MIT license requires that the copyright notice and the permission notice stay with every copy, so keep this file and `licenses/` in any copy of this repository. The exact commits are pinned in `upstream.lock.json`.

| Source | Copyright | License text | What comes from it |
|---|---|---|---|
| [pstack](https://github.com/cursor/plugins/tree/main/pstack) | Copyright (c) 2026 Lauren Tan | `licenses/pstack-LICENSE` | Everything under `skills/` and `agents/` that is not listed below. `skills/setup-droid-stack/references/models.md` is adapted from pstack's `setup-pstack` skill, and `scripts/claude_code_names.py` from the name tables in pstack's `docs/harness/claude-code.md`. |
| [cursor-team-kit](https://github.com/cursor/plugins/tree/main/cursor-team-kit) | Copyright (c) 2026 Cursor | `licenses/cursor-team-kit-LICENSE` | `skills/deslop` and `skills/control-cli`, unchanged. `skills/control-ui`, with a browser safety section added. |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Copyright (c) 2026 Matt Pocock | `licenses/mattpocock-skills-LICENSE` | `skills/grill-with-docs` (from `grill-with-docs` and `grilling`), `skills/domain-modeling`, `skills/to-spec`, `skills/to-tickets`, the tracker seeds in `skills/setup-droid-stack/references/tracker-*.md`, and parts of `skills/setup-droid-stack` (from `setup-matt-pocock-skills`). |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | Copyright (c) 2025 Addy Osmani | `licenses/addyosmani-agent-skills-LICENSE` | `agents/test-engineer.md` (from `agents/test-engineer.md` and `skills/test-driven-development`), `skills/test-review` (from the `/ship` command's test-engineer step and the weakened-test checks in `skills/constraint-driven-development`), the test plans in `skills/droid-mode/playbooks/qa-handoff.md` and the browser safety section in `skills/control-ui` (from `skills/browser-testing-with-devtools`). |

## Changes to upstream files

- Files copied from pstack: `scripts/claude_code_names.py` replaces Cursor tool, model, and path names with the Claude Code names in every markdown file. Further changes are the diffs in `patches/`, one per changed file. The tracker seeds from mattpocock/skills are patched the same way.
- Files adapted from mattpocock/skills: rewritten to follow pstack's conventions and the stage split. `upstream.lock.json` lists each one under `adapted` with its upstream source.
- Files adapted from addyosmani/agent-skills: rewritten to the testing tiers and pstack's conventions. Only the license is copied as is. `upstream.lock.json` lists each one under `adapted` with its upstream source.
- New here: `skills/principle-test-by-risk-tier`, `skills/setup-droid-stack`, `skills/droid-mode/playbooks/qa-handoff.md`, `skills/droid-mode/references/gitlab.md`, `WORKFLOW.md`, and `scripts/`.
