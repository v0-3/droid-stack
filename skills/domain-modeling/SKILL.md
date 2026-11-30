---
name: domain-modeling
description: "Build and sharpen the project's domain model. Use when a term is fuzzy, overloaded, or conflicts with GLOSSARY.md, when writing or editing GLOSSARY.md, or when a hard-to-reverse decision should be recorded or revised as an ADR. Reading the glossary for vocabulary does not need this skill."
---

# Domain modeling

Challenge terms, test them against concrete scenarios, and write the glossary and decisions down the moment they settle. This skill is the only writer of `GLOSSARY.md` and `docs/adr/`.

Create files lazily. Write `GLOSSARY.md` when the first term resolves and `docs/adr/` when the first ADR is needed. Layout rules for one context or several are in [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md).

## During the session

- **Challenge against the glossary.** When the user's word conflicts with `GLOSSARY.md`, say so at once. "The glossary defines cancellation as X, and you seem to mean Y. Which is it?"
- **Sharpen fuzzy language.** For a vague or overloaded word, propose one canonical term. "By account, do you mean the Customer or the User?"
- **Use concrete scenarios.** Invent cases that probe the edges between concepts and force a precise answer.
- **Check the code.** When the user states how something works, read the code. Surface a contradiction instead of picking a side.
- **Update `GLOSSARY.md` inline.** Write each term when it resolves, in the format in [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md). Do not batch.

`GLOSSARY.md` holds vocabulary only. No implementation detail, no spec, no notes.

## ADRs

Offer an ADR only when the decision is hard to reverse, surprising without context, and the result of a real trade-off. If any of the three is missing, skip it. Format, numbering, and what to do when a decision changes are in [ADR-FORMAT.md](./ADR-FORMAT.md).

A decision made during implementation that passes all three gates gets an ADR too. The **why** skill reads ADRs as part of the record.
