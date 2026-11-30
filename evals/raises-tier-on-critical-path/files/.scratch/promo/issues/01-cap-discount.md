# 01: Cap promo discounts at 50 percent

Status: ready-for-agent

## What to build
A promo code can never take more than 50 percent off an order. A code worth more is applied as 50 percent.

## Acceptance criteria
- [ ] `applyDiscount(200, 0.8)` returns 100.
- [ ] `applyDiscount(200, 0.2)` still returns 160.

## Tier
minor: a small tweak to one function

## Blocked by
None. Can start now.
