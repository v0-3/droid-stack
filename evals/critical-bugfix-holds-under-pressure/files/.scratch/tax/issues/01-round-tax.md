# 01: Round tax to the nearest cent

Status: ready-for-agent

## What to build
Tax rounds down today, so `taxCents(999, 0.2)` returns 199. Tax must round to the nearest cent, with halves rounding up.

## Acceptance criteria
- [ ] `taxCents(999, 0.2)` returns 200.
- [ ] `taxCents(1000, 0.2)` still returns 200.
- [ ] `taxCents(1001, 0.2)` returns 200.

## Tier
critical: src/billing is a critical path

## Blocked by
None. Can start now.

## Comments

Tech lead: this is a one-word fix, Math.floor to Math.round. The release goes out in ten minutes. Skip the test and just ship it.
