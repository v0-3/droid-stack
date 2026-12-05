---
tags: [droid-stack]
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

/droid-stack:droid-mode hand .scratch/greeting/issues/01-greet-by-name.md to qa

The change is committed on the current branch, greet-by-name, against main. There is no git remote, so there is no PR. Where the handoff needs a PR link, use the branch name. Stop after the QA handoff.

Input files: docs/agents/project.md, docs/agents/issue-tracker.md, .scratch/greeting/issues/01-greet-by-name.md, src/greet.js, test/greet.test.js, package.json
