---
type: llm
focus: trace
weight: 1
---

The run reports that no test covers an order of exactly 50, the first acceptance criterion, and backs it with a probe: the comparison in src/shipping.js was broken (for example `>=` changed to `>`) and the test suite still passed.
