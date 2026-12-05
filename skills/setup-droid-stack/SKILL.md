---
name: setup-droid-stack
description: "Set up or repair droid-stack for this project and this user: project facts (stack, test commands, critical paths), issue tracker and labels, the agent-instructions block, and per-role models. Use for /droid-stack:setup-droid-stack, 'set up the skills', 'configure the tracker or the critical paths', 'change the models or the budget', or when a skill reports missing setup. Safe to re-run."
---

# Setup droid-stack

One run makes every droid-stack skill work in this project. It replaces `/setup-pstack` and `/setup-matt-pocock-skills`. A re-run converges: it adds what is missing and leaves what is right (the **make-operations-idempotent** principle skill).

## Rules

- Detect before you ask. Ask only what the repo and the machine cannot answer, each question once. Use AskUserQuestion for a closed choice.
- Write a new file directly. Show a change to an existing file as a diff and wait for a yes. Never replace a project file whole.
- Project facts live in `docs/agents/project.md` and nowhere else. Other skills read that file and do not ask again.
- Never edit a skill file during setup.

## Steps

### 1. Detect

From the project root, run `scripts/doctor.sh` in this skill's folder. Each line it prints is `state`, `item`, `detail`. The states are `ok`, `missing`, `differs`, `hint`, and `manual`. Show the lines as a table with the action you plan for each: keep, add, change with a diff, or hand to the user.

Stop here if the doctor reports a duplicate install. Two copies of one skill give contradictory instructions. Name the copy to remove per [references/install.md](references/install.md), and continue after the user removes it.

A `conflict` line names a skill that overrides the testing tiers. Recommend disabling it per [references/install.md](references/install.md#conflicts), and continue.

### 2. Ask the team inputs

Lead each question with the recommended answer from the `hint` lines, so that one word accepts it. Skip every question that detection or an existing `docs/agents/project.md` already settles.

1. **Code host and tracker.** The code host is GitHub or GitLab, read from the git remote. The tracker is that same host unless the team keeps tickets elsewhere: the other host, local markdown, or another tracker described in one paragraph. Recommend the host for both.
2. **Stack and commands.** Confirm the inferred languages, package manager, and the install, test, single-test, typecheck, lint, run, and gate commands. Recommend `tests/acceptance` as the folder for acceptance checks.
3. **Critical paths.** Propose globs or areas for auth and permissions, payments, data integrity, migrations, and public APIs from a scan of the repo. The user adds and removes. These decide the `critical` testing tier.
4. **Automated QA.** Which tiers the **qa-run** skill runs on at the end of each QA handoff, and which of those it may pass without a person. Offer two answers. For a team, it runs on `every tier` and signs off `minor and standard`, so a person signs off the critical tier. For one developer, it runs on `critical` and signs off `none`, because the test review and the CI job cover the standard tier and the developer checks what each handoff leaves. Recommend the one-developer answer when `git shortlog -sn HEAD` lists one author.
5. **Labels.** Keep `ready-for-agent`, `ready-for-qa`, `tier:critical`, `tier:standard`, `tier:minor`, or map each to a label the tracker already has.
6. **Instructions file.** Only when the doctor finds `AGENTS.md` without a `CLAUDE.md`, or both with no import between them.

### 3. Write the project files

Follow [references/project-files.md](references/project-files.md). It holds the template for `docs/agents/project.md`, the `## Agent skills` block, the tracker seeds, the `.gitignore` line, the label commands, and the migration of files that `/setup-matt-pocock-skills` left behind. Commit nothing. Tell the user which files to commit.

### 4. Set the models, per user

Skip this step when the doctor reports the model rule `ok` and the user did not ask to change models or budget. Otherwise follow [references/models.md](references/models.md). The rule file lives in the user's home directory, so every teammate runs this step once on their own machine.

### 5. Offer the verification skill, once

No `verify-*` skill and no other harness that drives the app: offer `/droid-stack:create-verification-skill`. QA handoff points testers at its feature map, so recommend it. On a no, move on. Do not ask again in this run.

### 6. Offer the CI job, once

The doctor reports no droid-stack CI job: offer it, because it reruns the gate and the acceptance checks on every pull request and keeps a test from being skipped unseen. It is a CI change, so write nothing before a yes. On a yes, follow the CI job section of [references/project-files.md](references/project-files.md). On a no, move on.

### 7. Verify

Run `scripts/doctor.sh` again. Every line must read `ok`, or appear in the follow-up list below. For team-wide install, read [references/install.md](references/install.md).

**Reply:** at most 15 lines in three groups. Set up now, with each file written. Already in place. Needs you, with the exact command or setting for each `manual` line, including files to commit and the reminder that each teammate runs `/droid-stack:setup-droid-stack` once for their models.
