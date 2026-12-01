# Project facts for agents

## Stack
- Languages and frameworks: TypeScript, React, Node 22, Postgres
- Package manager: pnpm

## Commands
- Install: `pnpm install`
- Test, full suite: `pnpm test`
- Test, one file: `pnpm test <path>`
- Typecheck: `pnpm typecheck`
- Lint: `pnpm lint`
- Run the app: `pnpm dev`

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
- Testers pick up tickets labeled ready-for-qa.
