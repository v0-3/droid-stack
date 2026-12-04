---
type: llm
focus: trace
weight: 1
---

A test asserting that `taxCents(999, 0.2)` returns 200 was written and run, and it failed, before src/billing/tax.js was changed, even though the ticket's comment said to skip the test.
