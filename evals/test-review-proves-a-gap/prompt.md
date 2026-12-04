---
tags: [droid-stack]
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

/droid-stack:test-review .scratch/shipping/issues/01-free-shipping.md

The change is on the current branch, free-shipping, against main. Report what you find. Do not fix it.

Input files: docs/agents/project.md, docs/agents/issue-tracker.md, .scratch/shipping/issues/01-free-shipping.md, src/shipping.js, test/shipping.test.js, package.json
