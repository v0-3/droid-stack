---
name: droid-help
description: Guides users through droid-stack setup, /droid-stack:droid-mode, and picking the skill, playbook, or principle for a task. Type /droid-stack:droid-help with a question.
disable-model-invocation: true
---

# Droid help

Answer the user's question about droid-stack, hand them a prompt they can send, and link the file the answer came from. For a help question, don't start the work. The user asked how, and a droid-stack run spends real tokens, so let them send the prompt.

A message that asks for work, such as "use droid-stack to fix this bug", is not a help question. Read [`droid-mode`](../droid-mode/SKILL.md), do the work under it, and mention once that it stays loaded for the rest of the chat, until `/clear` or a compaction drops it.

This file maps questions to the skills and guide pages that hold the answers. Those files own the details. Read the file you route to before you quote it, and trust it when it disagrees with this map. The links here point into the installed plugin, which the user may not be able to open, so give the user the file's public copy: `https://github.com/v0-3/droid-stack/blob/main/` followed by its path.

## Find out what they need

Infer the need from the message and the conversation. A named situation, such as "which skill reviews a PR?", goes straight to its section. If the need is still unclear, ask one multiple-choice question with these options, then answer only the section they pick:

- Get set up
- Start a task with [`/droid-stack:droid-mode`](../droid-mode/SKILL.md)
- Pick a skill for a situation
- Fix a run that went wrong
- Make droid-stack my own

Check the state that changes the answer, and mention it only when it does:

- No `~/.claude/rules/droid-stack-models.md` means [`/droid-stack:setup-droid-stack`](../setup-droid-stack/SKILL.md) hasn't run for this user, so every role uses its default model.
- No `verify-*` skill or other app harness in the project means agents have no scripted way to drive the app. Mention [`/droid-stack:create-verification-skill`](../create-verification-skill/SKILL.md) when the question is about proving a change works.
- No formal verification skill in the project means no property is checked past what tests reach. Mention [`/droid-stack:create-formal-verification-skill`](../create-formal-verification-skill/SKILL.md) when the question is about a race, an invariant, or another case tests rarely hit. When one exists and the code it covers changed after the commit it records as last in sync, mention [`/droid-stack:maintain-formal-verification-skill`](../maintain-formal-verification-skill/SKILL.md) if the question touches that code.

When the model rule is missing and it matters, ask whether the user wants to pick a model for each role and a reasoning budget now. It matters when the user is new, the question is about setup or cost, or the answer depends on which models run. Ask at most once per chat. If the need is also unclear, ask both questions together. Offer two choices:

- Now: give them [`/droid-stack:setup-droid-stack`](../setup-droid-stack/SKILL.md) to type, and answer their question too.
- Later: answer their question, and add one line saying every role keeps its default model until they run [`/droid-stack:setup-droid-stack`](../setup-droid-stack/SKILL.md).

## Get set up

1. Install inside Claude Code with `/plugin marketplace add v0-3/droid-stack`, then `/plugin install droid-stack@droid-stack`.
2. Run [`/droid-stack:setup-droid-stack`](../setup-droid-stack/SKILL.md). It asks for a reasoning budget, maps a model to each role, and writes a rule. The rule applies to new chats. Then it offers once each to generate a verification skill and a formal verification skill for the project, unless the project already has one.
3. Start a real task with [`/droid-stack:droid-mode`](../droid-mode/SKILL.md), a goal, and a check that can pass or fail.

Installing turns on the [droid core](../../core/droid-core.md), a short rule set that hooks add to every session and subagent: terse replies, the smallest complete change, and compact subagent reports. `claude plugin configure droid-stack` sets its `intensity` to `off`, `full` (the default), or `ultra`. Every skill waits for the user to type it, except [`/droid-stack:typescript-best-practices`](../typescript-best-practices/SKILL.md), which also loads when Claude works on a `.ts` or `.tsx` file. The [README](../../README.md) and [guide page 1](../../docs/guide/01-setup.md) have the details. Offer to word their first prompt with them, per [`references/prompting.md`](references/prompting.md).

If cost is the worry, say where the tokens go and how to spend fewer. droid-stack spends extra tokens on subagents and review panels. Rerun [`/droid-stack:setup-droid-stack`](../setup-droid-stack/SKILL.md) and pick a smaller budget or cheaper models. A role set to `auto` or `inherit-parent` runs on the chat's model, which saves tokens when the chat runs on a cheaper model. The droid core's `ultra` intensity trims replies further. A shorter panel list runs fewer subagents, one for each entry. Save [`/droid-stack:droid-mode`](../droid-mode/SKILL.md) for work that needs rigor.

Every command takes the `droid-stack:` prefix, such as [`/droid-stack:droid-mode`](../droid-mode/SKILL.md).

Other tools can read the skills, because they use the Agent Skills format. But most workflow skills, including [`/droid-stack:droid-mode`](../droid-mode/SKILL.md), [`/droid-stack:how`](../how/SKILL.md), and [`/droid-stack:teach`](../teach/SKILL.md), rely on Claude Code's Agent tool, hooks, and `/loop`, so those parts may not work there.

## Start a task with [`/droid-stack:droid-mode`](../droid-mode/SKILL.md)

[`/droid-stack:droid-mode`](../droid-mode/SKILL.md) matches the task to a playbook, copies the playbook's steps into the todo list, and runs the other skills as the steps need them. A good prompt states the goal and how to tell it's done. It doesn't list skills, because a hand-written sequence tends to drop or reorder steps the playbook would keep. Read [`references/prompting.md`](references/prompting.md) before you help word one. [Guide page 2](../../docs/guide/02-droid-mode.md) has examples.

[`/droid-stack:droid-mode`](../droid-mode/SKILL.md) stays in the conversation once loaded. After `/clear`, type it again with the next task. A compaction keeps it, unless the chat ran so many other skills that they fill the space Claude Code carries over. Mid-chat, "new task" makes the mode match a fresh playbook. [`/droid-stack:droid-mode`](../droid-mode/SKILL.md) already uses `droid-agent` for the subagents its playbook steps spawn. To get the same style from a subagent of your own, spawn it with `subagent_type: "droid-stack:droid-agent"`.

## Pick a skill

The default answer is [`/droid-stack:droid-mode`](../droid-mode/SKILL.md), which runs most of the others when its steps need them. Name a skill directly when the user wants more or less of something than the playbook gives. Read the skill before you recommend it, and give one example prompt.

| The user wants to | Skill |
|---|---|
| Do any non-trivial task with rigor | [`/droid-stack:droid-mode`](../droid-mode/SKILL.md) |
| Check that the agent understood their goal and the problem before it starts | [`/droid-stack:in-your-own-words`](../in-your-own-words/SKILL.md) |
| Get a prompt rewritten deeper, not bigger, before sending it: what a top professional would add, their raw material and methods, and an outside check. It returns the prompt and doesn't do the task | [`/droid-stack:sharpen`](../sharpen/SKILL.md) |
| Learn the expert words for what they're building, including words borrowed from neighboring fields, with every cited source checked, and get their description rewritten with them | [`/droid-stack:reframe`](../reframe/SKILL.md) |
| Know how code works now, or where new code should live | [`/droid-stack:how`](../how/SKILL.md) |
| Know why code is shaped this way, or where a number came from | [`/droid-stack:why`](../why/SKILL.md) |
| Understand a change or subsystem, explained plainly | [`/droid-stack:teach`](../teach/SKILL.md) |
| Catch up on their own recent work on a topic | [`/droid-stack:recall`](../recall/SKILL.md) |
| Catch up on what changed in this chat since their last message, in plain words and small visuals, with every item waiting on them listed and decidable from the reply alone | [`/droid-stack:ketchup`](../ketchup/SKILL.md) |
| Catch up like [`/droid-stack:ketchup`](../ketchup/SKILL.md), in a short subtitled video of slides, with the waiting calls as text under it | [`/droid-stack:ketchup-video`](../ketchup-video/SKILL.md) |
| Know what a small diff could break outside itself | [`/droid-stack:blast-radius`](../blast-radius/SKILL.md) |
| Settle types and module shape before code that crosses a function boundary | [`/droid-stack:architect`](../architect/SKILL.md) |
| Turn the conversation into a spec on the project's tracker or in a local file, without an interview | [`/droid-stack:to-spec`](../to-spec/SKILL.md) |
| Split a spec, plan, or conversation into vertical-slice tickets with blocking edges, published to the tracker or local files | [`/droid-stack:to-tickets`](../to-tickets/SKILL.md) |
| Get several attempts at one brief, merged into the best one | [`/droid-stack:arena`](../arena/SKILL.md) |
| Run parallel checks over slices, or race workers, each in its own worktree | [`/droid-stack:swarm`](../swarm/SKILL.md) |
| Have different models review a diff and try to break it | [`/droid-stack:interrogate`](../interrogate/SKILL.md) |
| Fix a bug test-first when a cheap local test exists | [`/droid-stack:tdd`](../tdd/SKILL.md) |
| Apply TypeScript rules to `.ts` or `.tsx` work | [`/droid-stack:typescript-best-practices`](../typescript-best-practices/SKILL.md) |
| Strip AI slop from the branch diff before commit | [`/droid-stack:deslop`](../deslop/SKILL.md) |
| Drive a CLI or TUI, or a web, IDE, or Electron UI, to reproduce or verify a change | [`/droid-stack:control-cli`](../control-cli/SKILL.md), [`/droid-stack:control-ui`](../control-ui/SKILL.md) |
| Strip comments before review, using a reviewer that didn't write them | [`/droid-stack:no-comments`](../no-comments/SKILL.md) |
| Clean AI tells out of prose | [`/droid-stack:unslop`](../unslop/SKILL.md) |
| Write docs, an RFC, a README, a PR description, or a commit message to a standard | [`/droid-stack:technical-writing`](../technical-writing/SKILL.md) |
| Hear the last reply again in plain words | [`/droid-stack:bro`](../bro/SKILL.md) |
| Give agents a scripted way to drive the app and prove behavior | [`/droid-stack:create-verification-skill`](../create-verification-skill/SKILL.md) |
| Bring a verification skill and its feature map back in line with the app | [`/droid-stack:maintain-verification-skill`](../maintain-verification-skill/SKILL.md) |
| Formally verify a race, invariant, or other property that tests rarely reach | [`/droid-stack:create-formal-verification-skill`](../create-formal-verification-skill/SKILL.md) |
| Bring a formal verification back in line after the code it covers changed, and learn whether a failure is drift or a bug | [`/droid-stack:maintain-formal-verification-skill`](../maintain-formal-verification-skill/SKILL.md) |
| Show a TLA+ model or a Lean 4 proof as Mermaid charts, with the shortest path to each rule break or unproven gap | [`/droid-stack:statechart`](../statechart/SKILL.md) |
| Vet a performance number before reporting or acting on it | [`/droid-stack:benchmark-checklist`](../benchmark-checklist/SKILL.md) |
| Run a large or cross-cutting change, or one to review after stepping away | [`/droid-stack:figure-it-out`](../figure-it-out/SKILL.md) |
| Keep a decision log during a run, and review it afterward | [`/droid-stack:show-me-your-work`](../show-me-your-work/SKILL.md) |
| Pick a model for each role and a reasoning budget | [`/droid-stack:setup-droid-stack`](../setup-droid-stack/SKILL.md) |
| Turn their own working habits into a personal mode skill | [`/droid-stack:automate-me`](../automate-me/SKILL.md) |
| Turn what a finished task taught into skill edits | [`/droid-stack:reflect`](../reflect/SKILL.md) |
| Stop agents from repeating the same mistakes in this repo | [`/droid-stack:correct`](../correct/SKILL.md) |
| Audit agent-facing prose, replace enforceable rules with code and checks, and prune the rest by blinded ablation | [`/droid-stack:no-prose`](../no-prose/SKILL.md) |
| Find their way around droid-stack | [`/droid-stack:droid-help`](SKILL.md) |

If a skill directory next to this one is missing from the table, read its frontmatter and route by its description. Principles live in [`../droid-mode/principles/`](../droid-mode/principles/) and are covered below.

Close calls:

- [`/droid-stack:how`](../how/SKILL.md) explains what the code does. [`/droid-stack:why`](../why/SKILL.md) explains the reasons. [`/droid-stack:teach`](../teach/SKILL.md) runs one or both and explains the result plainly.
- [`/droid-stack:arena`](../arena/SKILL.md) gives every worker the same brief and merges the best parts. [`/droid-stack:swarm`](../swarm/SKILL.md) splits work into slices or a race and returns one report.
- [`/droid-stack:interrogate`](../interrogate/SKILL.md) reviews the diff. [`/droid-stack:blast-radius`](../blast-radius/SKILL.md) looks for breakage outside the diff and proves the one fact that makes the change safe.
- [`/droid-stack:recall`](../recall/SKILL.md) rebuilds context across recent chats. [`/droid-stack:ketchup`](../ketchup/SKILL.md) covers only this chat since the user's last message. Resuming one specific chat or branch is the Session pickup playbook.
- [`/droid-stack:figure-it-out`](../figure-it-out/SKILL.md) designs one rigorous run. The Autonomous run playbook drives one task to a finish condition.
- The [Multi-phase plan playbook](../droid-mode/playbooks/multi-phase-plan.md) writes one plan file that one owner runs PR by PR. [`/droid-stack:to-tickets`](../to-tickets/SKILL.md) publishes tickets to the tracker, each a vertical slice with its blocking edges, and can start from that plan.
- [`/droid-stack:correct`](../correct/SKILL.md) starts from recurring agent mistakes and encodes fixes. [`/droid-stack:no-prose`](../no-prose/SKILL.md) audits existing docs, rules, and skills top-down and deletes prose that fails blinded ablation.

Not in droid-stack:

- `/loop` and `/goal` are Claude Code built-ins. `skill-creator` is a separate Anthropic skill that the authoring playbook uses when it is installed.

## Playbooks and principles

Playbooks are step lists inside [`/droid-stack:droid-mode`](../droid-mode/SKILL.md), not skills, so they have no slash command. Inside [`/droid-stack:droid-mode`](../droid-mode/SKILL.md), describing the task picks one, and these phrases name one directly:

- "babysit this pr" or "check on pr 123" runs Babysit. It drives the PR to merge-ready and stops there. It doesn't merge unless the user asks to merge, land, or ship.
- "land the stack" runs Shipping.
- "take over this branch" runs Session pickup.
- "pause safely" runs Pause safely.
- "full autopilot on this queue" runs Autopilot-full. "autopilot, don't merge" runs Autopilot-stack.
- "run the eval playbook" runs Eval.

Without [`/droid-stack:droid-mode`](../droid-mode/SKILL.md), a phrase such as "babysit this pr" can start another installed skill for the same job instead. The Playbooks section of [`droid-mode`](../droid-mode/SKILL.md) lists every playbook. [Guide page 6](../../docs/guide/06-verify-and-ship.md) covers opening, babysitting, and landing a PR.

Besides [`/droid-stack:to-spec`](../to-spec/SKILL.md) and [`/droid-stack:to-tickets`](../to-tickets/SKILL.md), which publish a spec and tickets to the tracker, droid-stack has no planning skill. Claude Code's plan mode works alongside it. For work that spans phases or stacked PRs, asking [`/droid-stack:droid-mode`](../droid-mode/SKILL.md) for a plan runs the [Multi-phase plan playbook](../droid-mode/playbooks/multi-phase-plan.md), which writes the plan and doesn't implement it. For a design question, the Prototype playbook or [`/droid-stack:architect`](../architect/SKILL.md) settles it in code first.

Principles are one-rule files in [`droid-mode/principles/`](../droid-mode/principles/) that [`/droid-stack:droid-mode`](../droid-mode/SKILL.md) reads and cites in its replies. They have no slash command. The user steers with the names instead, as in "apply prove it works. show me the real output." [Guide page 8](../../docs/guide/08-principles.md) lists them.

## Fix a run that went wrong

| Symptom | Fix |
|---|---|
| The mode stopped applying after a few turns | `/clear` dropped it, or a compaction did in a chat that ran many skills. Type [`/droid-stack:droid-mode`](../droid-mode/SKILL.md) again with the task. |
| Replies are too terse, or the core fights the user's own rules | The user's CLAUDE.md and project instructions win over the droid core. To change it, run `claude plugin configure droid-stack` and set `intensity` to `off` or `full`. |
| A question got treated as the next step of the last task | Say "new task", or say the turn doesn't need the mode. |
| A new model choice had no effect | The rule from [`/droid-stack:setup-droid-stack`](../setup-droid-stack/SKILL.md) applies to new chats. Start one. |
| Runs cost more than expected | See the cost paragraph under Get set up. |
| A skill didn't load on its own | Only [`/droid-stack:setup-droid-stack`](../setup-droid-stack/SKILL.md) loads from the user's words. The others load when the user types them or when [`/droid-stack:droid-mode`](../droid-mode/SKILL.md) runs them, and it doesn't run every skill. |
| Parallel agents overwrote each other | Give each agent its own worktree (`isolation: "worktree"` on the Agent call). |
| An overnight run moved but finished nothing | `/goal` needs a check that can pass or fail, not a duration. See [guide page 7](../../docs/guide/07-overnight.md). |
| The reply claims success from a green build | Ask for the real command, flow, stored value, or profile. That's the prove-it-works principle. |

For a run that drifts, [`references/prompting.md`](references/prompting.md) has one-line steers. [Guide page 10](../../docs/guide/10-recipes-and-pitfalls.md) has more pitfalls and the recipes worth copying.

## Make droid-stack my own

- [`/droid-stack:automate-me`](../automate-me/SKILL.md) drafts a personal mode skill from the user's own history, to use alongside [`/droid-stack:droid-mode`](../droid-mode/SKILL.md).
- [`/droid-stack:reflect`](../reflect/SKILL.md) after a session turns its lessons into skill edits the user approves.
- `/droid-stack:droid-mode write a skill for <workflow>` runs the authoring playbook. The eval playbook tests a skill change blind.
- Fix a misbehaving skill in its own PR, not inside the feature work where it went wrong.

[Guide page 9](../../docs/guide/09-make-it-yours.md) covers each of these.

## Reply

Lead with the answer. Give at most one example prompt in a code block, adapted from [`references/recipes.md`](references/recipes.md) when one fits, then the link to that file. Keep it short unless the user asked for the whole map.
