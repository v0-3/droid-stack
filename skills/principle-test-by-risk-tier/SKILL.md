---
name: principle-test-by-risk-tier
description: "Apply before planning or writing tests for a change, and when a ticket needs a tier. Pick the risk tier (critical, standard, minor) and let it set the testing effort. When unsure between two tiers, take the higher."
disable-model-invocation: true
---

# Test by Risk Tier

Testing effort follows the cost of a wrong change, not the size of the diff.

| Tier | Applies to | Testing requirement |
|---|---|---|
| **critical** | Core business logic, auth and permissions, payments, data integrity, migrations, public APIs, and every path under Critical paths in `docs/agents/project.md` | Failing test first, then the implementation, then refactor, per the **tdd** skill (`../tdd/SKILL.md`) |
| **standard** | New features and non-trivial changes outside critical paths | Tests written with or after the implementation, covering the main behavior and the key edge cases |
| **minor** | Copy, styling, config, small refactors, low-risk bug fixes | No new tests. Run the existing suite. Add a regression test only for a bug fix where it is cheap |

- Classify by what the change touches, not by its title. One critical file makes the whole change critical.
- Unsure between two tiers, take the higher.
- A refactor is minor only when an existing check already exercises the code that moves. Otherwise it is standard, and the characterization test comes first.
- A change that preserves behavior on a critical path is still critical. Behavior that stays the same has no failing test, so its first step is a characterization test that passes before the change and after it.
- A bug fix gets a regression test. Critical writes it first and sees it fail. Standard adds it with the fix, or uses the closest executable check when the **tdd** skill calls a test impractical. Minor adds one only where it is cheap.
- State the tier once, before the first edit, on one line: `Tier: <tier>, <reason>`. Then proceed. Do not wait for an answer. A human overrides by naming a tier, and the override holds for the task.
- A ticket's `## Tier` section is a proposal. Confirm it or adjust it, and say which. Raise it freely. Lower it only with the reason on that line.
- Every tier runs the full suite before done. The gate in `docs/agents/project.md` includes it, so a gate pass at the final tree counts. The tier sets which new tests exist, never whether the suite is green.
- With no `docs/agents/project.md`, classify from the table alone and tell the user once to run `/droid-stack:setup-droid-stack`.

This principle sets how much to test. What makes a test worth keeping is the **test-behavior-not-implementation** principle skill.
