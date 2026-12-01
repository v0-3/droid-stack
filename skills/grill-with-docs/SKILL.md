---
name: grill-with-docs
description: "Planning stage 1. Interview the user about a plan or design until every decision is settled, and write the glossary and ADRs as terms and decisions resolve. Use for /droid-stack:grill-with-docs, before /droid-stack:to-spec or /droid-stack:to-tickets."
disable-model-invocation: true
---

# Grill with docs

Interview the user until you share one understanding of the change. Record vocabulary and hard decisions while you go. The output is settled decisions in this conversation, a sharper `GLOSSARY.md`, and the occasional ADR. No code, no spec.

Before the first question, read `../domain-modeling/SKILL.md` in full and apply it for the whole session. Read `GLOSSARY.md` and the ADRs for the area if they exist.

## The interview

Treat the plan as a design tree. Every decision branches into the decisions that hang off it. The frontier is every decision whose prerequisites are settled, so you can ask it now without guessing.

Work in rounds. Ask the whole frontier in one round, as plain chat text and not through a question tool, because a picker pushes toward canned options and these answers need the user's own words. Number each question and give your recommended answer. Word each question so that "yes" accepts the recommendation.

```
Q1. <title>: <question, with the options when there are options>
Recommended: <your answer>

Q2. <title>: <question>
Recommended: <your answer>
```

Wait for the answers. Then recompute the frontier and ask the next round. A question that depends on an open question in this round belongs to a later round.

## Who settles what

- **Facts are yours.** Anything the code, the tracker, or a tool can answer, look up. Send a fresh subagent for a lookup that would flood this context, and keep asking the questions that do not depend on it.
- **A fork a run can settle is a fact.** Layout, timing, feasibility, which approach behaves better: build the throwaway per `../droid-mode/playbooks/prototype.md` and bring back the evidence with a recommendation. Do not ask the user to guess.
- **Decisions are the user's.** Product behavior, scope, priority, and preference go to the user, and you wait. Never answer these yourself.

## Done

The session is done when the frontier is empty and the user confirms the understanding is shared. An empty frontier alone is not a go. Do not start building.

Then name the next step for the user to type, in this same conversation so the decisions stay in context:

- Work that spans several sessions: `/droid-stack:to-spec`, then `/droid-stack:to-tickets`.
- Work that fits one session but several PRs: `/droid-stack:to-tickets`.
- One small change: `/droid-stack:droid-mode` with the goal and the done check.

**Reply:** the decisions settled, as a short list. Glossary terms added or changed. ADRs written. Anything still open and who owns it.
