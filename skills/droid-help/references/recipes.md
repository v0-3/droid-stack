# Prompts worth copying

Swap in the real paths, skills, and done checks. Informal wording works.

## Understand

- `/droid-stack:droid-mode read <thread>. restate the underlying issue in your own words, in plain english.`
- `/droid-stack:in-your-own-words <long or messy ask>`
- `/droid-stack:sharpen <the prompt you're about to send>`
- `/droid-stack:droid-mode investigate why <symptom>. give me what we know, what data you used, and your best hypotheses. don't change any code yet.`
- `use /droid-stack:how to understand <subsystem>. then use /droid-stack:why to find out why it broke recently.`
- `/droid-stack:recall my work on <topic> from last week, then read <issue>.`
- `/droid-stack:teach me why you implemented it this way and not <other way>. what did you trade off?`
- `/droid-stack:droid-mode take over this branch. read the decision log, find what's done, and continue. don't redo finished work.`

## Build

- Bug: `/droid-stack:droid-mode <symptom>. repro first, then fix and verify.`
- Bug in an app: `/droid-stack:droid-mode repro this with /verify-<app>. if it repros on main, fix it and show me a video as proof.`
- Bug with a cheap test: `/droid-stack:droid-mode repro <bug> first. if there's a cheap test path, /droid-stack:tdd it. then fix and rerun.`
- Feature: `/droid-stack:droid-mode add <behavior>. <current output> stays byte-identical. verify both.`
- Refactor: `/droid-stack:droid-mode move <code> into one module, zero behavior change. record the current output first and prove it's unchanged after.`
- Perf: `/droid-stack:droid-mode <operation> takes <time> on <fixture>. trace it, fix the measured cause, show me before and after.`

## Design and plan

- `/droid-stack:droid-mode prototype a few options for <feature>. take screenshots or videos for me to compare.`
- `/droid-stack:droid-mode we need <feature>. /droid-stack:architect it first, and answer open questions with prototypes. let me review before proceeding.`
- `/droid-stack:droid-mode write a tutorial for how i would use <new package> first. then /droid-stack:teach me why it beats the current one.`
- `ask /droid-stack:arena for a second opinion on this thread and our approach.`
- `/droid-stack:droid-mode turn this design into a plan. small verifiable PRs, each with its own verification steps.`
- `/droid-stack:droid-mode plan the migration of <library> to <target>. small verifiable PRs. the result must match the original exactly, bugs included.`

## Review and ship

- `/droid-stack:interrogate the whole branch, but skeptically. don't change anything yet. no nitpicks unless it's a real bug or regression.` Read the Dropped list too.
- `/droid-stack:swarm check every package under <dir> against its check script. one worker per package. one report.`
- `/droid-stack:droid-mode open the pr. small ordered commits, evidence in the description.`
- `/droid-stack:droid-mode babysit this pr. get it green.` For status only: `/droid-stack:droid-mode check on pr <number>. anything outstanding?`
- `/droid-stack:droid-mode land the stack.`

## Away and back

- `/droid-stack:droid-mode im going to bed. <goal> in a fresh worktree off <base>. done means <checks>. keep a decision log. don't ask me before committing. /loop until done. if you're truly stuck after a few hours, stop and write up why.`
- `/droid-stack:show-me-your-work catch me up on what you did last night.` Read its Attention section first.
- `/droid-stack:ketchup` catches you up on this chat since your last message and lists every call that waits on you.
- `/droid-stack:droid-mode full autopilot on this queue. each item is independent.`
- `/droid-stack:droid-mode autopilot these changes, but don't merge. i'll land them.`
- `/droid-stack:reflect capture what we learned so the next run doesn't repeat it.` Approve only edits that change a future decision.
- `/droid-stack:bro` restates the last reply in plain words.
