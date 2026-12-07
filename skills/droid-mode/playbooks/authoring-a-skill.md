### Authoring or modifying a skill

**You own the skill's voice.**

1. Use the `skill-creator` skill when the session has it. Otherwise follow Anthropic's skill authoring rules: a `description` that says what the skill does and when to use it, a SKILL.md under 500 lines, and reference files one level deep.
2. Validate the skill: frontmatter has `name` and `description`, referenced files exist, cross-skill links resolve.
3. Test cases if structural. Skip if subjective.
4. Run **Opening a PR**.

When in doubt, delete. Keep only prose that changes a decision. Tell it to do the thing and skip the reason. Explain only when the rule is confusing without one. Match tone to scope. Point at structural sources (types, READMEs, config) per the [encode-lessons-in-structure](../principles/encode-lessons-in-structure.md) principle. Delegate to other skills by path. Don't restate. A workflow you keep hitting but isn't captured → propose a new skill.

**Reply:** summary of the skill, key design decisions, validation notes.
