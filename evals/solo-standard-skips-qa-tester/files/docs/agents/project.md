# Project facts for agents

## Stack
- Languages and frameworks: JavaScript, Node 22
- Package manager: npm

## Commands
- Install: `none`
- Test, full suite: `node --test`
- Test, one file: `node --test <path>`
- Typecheck: none
- Lint: none
- Run the app: none
- Gate, before a push: `node --test`

## Critical paths
A change that touches one of these is tier `critical`.
- `src/auth/**`: sign-in and permission checks
- `src/billing/**`: prices and payments
- `db/migrations/**`: schema changes

## Code host
- Host: github

## Tracker
- Type: local
- Operations: `docs/agents/issue-tracker.md`

| Role | Label in this tracker |
|---|---|
| ready-for-agent | `ready-for-agent` |
| ready-for-qa | `ready-for-qa` |
| tier:critical | `tier:critical` |
| tier:standard | `tier:standard` |
| tier:minor | `tier:minor` |

## Domain docs
- Layout: single-context

## QA
- Verification skill: none
- Acceptance checks: `tests/acceptance`
- Automated QA runs on: critical
- Automated QA signs off: none
- Testers pick up tickets labeled ready-for-qa.
