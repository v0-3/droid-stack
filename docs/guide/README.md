# The droid-stack guide

droid-stack works best when you stop micromanaging the agent. You describe what you want and how you'll know it's done. [`/droid-stack:droid-mode`](../../skills/droid-mode/SKILL.md) picks the playbook, runs the other skills as the steps need them, and shows you the evidence. This guide teaches that habit with realistic prompts.

Here's what you'll learn:

1. [Set up droid-stack](./01-setup.md). Install the plugin and pick your models.
2. [Route work through `/droid-stack:droid-mode`](02-droid-mode.md). Give it a goal and watch it pick a playbook.
3. [Understand the code](./03-understand.md). A read-only investigation, then [`/droid-stack:how`](../../skills/how/SKILL.md), [`/droid-stack:why`](../../skills/why/SKILL.md), [`/droid-stack:teach`](../../skills/teach/SKILL.md), and [`/droid-stack:recall`](../../skills/recall/SKILL.md) before you edit anything.
4. [Design the change](./04-design.md). [`/droid-stack:architect`](../../skills/architect/SKILL.md), [`/droid-stack:arena`](../../skills/arena/SKILL.md), [`/droid-stack:swarm`](../../skills/swarm/SKILL.md), [`/droid-stack:interrogate`](../../skills/interrogate/SKILL.md), prototypes, and plans before code locks in a shape.
5. [Build and clean the change](./05-build-and-clean.md). The build playbooks, [`/droid-stack:tdd`](../../skills/tdd/SKILL.md), [`/droid-stack:unslop`](../../skills/unslop/SKILL.md), and [`/droid-stack:no-comments`](../../skills/no-comments/SKILL.md).
6. [Verify and ship](./06-verify-and-ship.md). Prove behavior on the real app, formally verify what tests rarely reach, vet numbers with [`/droid-stack:benchmark-checklist`](../../skills/benchmark-checklist/SKILL.md), then open a focused PR and drive it to merged.
7. [Run work while you sleep](./07-overnight.md). Trust before loops, an overnight contract, a decision log you can audit, and playbooks that carry a whole queue of PRs.
8. [Steer with principle names](./08-principles.md). The 24 names that redirect an agent mid-task.
9. [Make it yours](./09-make-it-yours.md). Your own mode, [`/droid-stack:correct`](../../skills/correct/SKILL.md) for repeated mistakes, and how to test a skill change.
10. [Recipes and pitfalls](./10-recipes-and-pitfalls.md). Prompts to copy and mistakes to skip.

Read the pages in order the first time. After that, each page stands alone.

When you're stuck, or can't tell which skill fits, type [`/droid-stack:droid-help`](../../skills/droid-help/SKILL.md) with your question:

```text
/droid-stack:droid-help which skill should i use to review this branch?
```

It answers, hands you a prompt to send, and links the skill or guide page the answer came from. It doesn't start the work, because a droid-stack run spends real tokens, so you send the prompt when you're ready. It runs only when you type it.

## If you only remember one thing

Give the agent a goal and a way to check it, in your own words:

```text
/droid-stack:droid-mode the export writes duplicate rows when a retry lands mid-run. repro first, then fix and verify.
```

You don't need to name a playbook or list skills. "repro first" and a checkable outcome are all the routing signal [`/droid-stack:droid-mode`](../../skills/droid-mode/SKILL.md) needs. It matches the Bug fix playbook, copies the steps into a todo list, and calls the right skills as each step fires.

Next: [Set up droid-stack](./01-setup.md).
