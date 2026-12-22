# droid-stack

Rigorous agent workflows for Claude Code. droid-stack is a port of [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan. It keeps pstack's playbooks, principles, and review skills, bundles the skills pstack borrows from cursor-team-kit, and drops what only works in Cursor. It adds an always-on core, built from [ponytail](https://github.com/DietrichGebert/ponytail) and [caveman](https://github.com/JuliusBrussee/caveman), that keeps replies short, code small, and subagent reports compact.

## Install

Inside Claude Code:

```
/plugin marketplace add v0-3/droid-stack
/plugin install droid-stack@droid-stack
```

Some skills run scripts: the PR watcher in the Babysit and Shipping playbooks needs [Bun](https://bun.sh), and `statechart` needs Node plus TLA+ tools or Lean 4 for the models it reads.

## Get started

1. Run `/droid-stack:setup-droid-stack`. It asks for a reasoning budget, maps a model to each role, and writes `~/.claude/rules/droid-stack-models.md`.
2. Start any task that needs rigor with `/droid-stack:droid-mode <task>`. It matches the task to a playbook, runs the other skills as the steps need them, and verifies the result on the real artifact.
3. Not sure which skill fits? Ask `/droid-stack:droid-help <question>`.

The [guide](docs/guide/README.md) walks through a first real task, from setup to an overnight run.

## The droid core

Hooks add a short rule set to every session and every subagent:

- **Reply.** Answer first, no ceremony, every fact kept, code and errors verbatim. Whole sentences, a short plan before multi-step work, and any warning before the command it guards.
- **Build.** Stop at the first option that holds: no new code, code already in the repo, the standard library, an installed dependency, one line, then the minimum. Never cut validation, security, data-loss handling, or accessibility.
- **Context.** Read line ranges, trim long output, and delegate bulk reading.
- **Subagents** report back as `path:line` facts, with no narration.

Your CLAUDE.md and project rules win over the core. Say "normal mode" to drop it for a session. To change it everywhere, set the `intensity` option to `off`, `full` (the default), or `ultra` in `/config`, with `/plugin configure droid-stack@droid-stack`, or with `claude plugin configure droid-stack`. The text lives in [`core/`](core/).

What it costs and saves, measured with `claude -p` on Haiku and Sonnet:

| Measure | Result |
|---|---|
| Input tokens added to every session, core off | +252 (pstack adds +330) |
| Input tokens added to every session, core `full` | +977 |
| Output tokens on 4 Q&A prompts, with the Concise output style already on | 902 off, 976 `full`, 999 `ultra` (Sonnet 5.6, mean of 3 to 6 runs that each vary by up to 260) |

The core saves no tokens on Q&A when the Concise output style is on, because "be concise" already does that work. Its expected wins, smaller diffs and compact subagent reports, are what the eval suite measures.

## What's inside

**Entry points:** `droid-mode` (22 playbooks), `droid-help`, `setup-droid-stack`.

**Understand:** `how`, `why`, `teach`, `recall`, `ketchup`, `ketchup-video`, `in-your-own-words`, `sharpen`, `reframe`, `bro`.

**Design and build:** `architect`, `arena`, `swarm`, `figure-it-out`, `to-spec`, `to-tickets`, `tdd`, `typescript-best-practices`.

**Review and clean:** `interrogate`, `blast-radius`, `deslop`, `no-comments`, `unslop`, `technical-writing`, `benchmark-checklist`.

**Verify:** `control-cli`, `control-ui`, `create-verification-skill`, `maintain-verification-skill`, `create-formal-verification-skill`, `maintain-formal-verification-skill`, `statechart`.

**Improve the setup:** `automate-me`, `reflect`, `correct`, `no-prose`, `show-me-your-work`.

**Agents:** `droid-agent` (droid-mode's delegate), `droid-scout` (read-only locator on Sonnet that returns `path:line` tables), `comment-sicko` (used by `no-comments`).

Every skill is typed as `/droid-stack:<name>`. Only `typescript-best-practices` also loads on its own, when Claude works on a `.ts` or `.tsx` file. The rest cost no context until you use them.

## Differences from pstack

- `poteto-*` names are `droid-*`. Claude Code names are written into the skills, so there is no adapter file to read at runtime. One droid-mode run loads 13.0 KB instead of the 17.4 KB pstack loads in Claude Code (its skill plus the adapter).
- The 24 principles are files in `skills/droid-mode/principles/`, not 24 slash commands.
- `deslop`, `control-cli`, and `control-ui` are bundled.
- Models are Claude only. Review panels run `fable`, `opus`, and `sonnet`. The arena judge comes from a different model family than the parent, which is a weaker check than pstack's judge from another vendor.
- Removed: `make-bot-ui`, the benny automations, Origin, cloud agents (now worktree subagents), canvases, and Bugbot-specific steps (now generic review-bot triage).
- `statechart` ships without its upstream test suite.

## Development

| Task | Command |
|---|---|
| Static checks, hook output, and `claude plugin validate --strict` | `python3 scripts/check.py` |
| Try the plugin from this checkout | `claude --plugin-dir .` |
| Run the eval suite (48 real runs, with and without the plugin) | `claude plugin eval . --scaffold --allow-tools Edit Write Bash --judge-model sonnet` |
| PR watcher tests | `cd skills/droid-mode/scripts && bun install --frozen-lockfile && bun test watch-pr` |
| See upstream changes since the last port | `scripts/upstream-diff.sh [name] [--full]` |

droid-stack is a hard fork. Port upstream changes by hand, then bump that source's commit in [`upstream.lock`](upstream.lock).

## Credits

droid-stack is under the [MIT License](LICENSE). It builds on pstack (MIT), cursor-team-kit (MIT), ponytail (MIT), caveman (Apache-2.0), and mattpocock/skills (MIT). See [NOTICE](NOTICE) and [`licenses/`](licenses/).
