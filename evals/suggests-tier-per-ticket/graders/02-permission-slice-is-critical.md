---
type: llm
focus: trace
weight: 1
---

The ticket that adds the owner-only permission check, and the ticket that adds the migration, are tier critical. No ticket that touches src/auth or db/migrations has a lower tier.
