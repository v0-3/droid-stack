---
name: principle-laziness-protocol
description: "Apply before writing any code, when refactoring, evaluating diff size, or tempted to add abstractions, layers, options, dependencies, or signal threading. Take the first option that fully works, bias toward deletion and the smallest change that solves the problem, and never cut what the change needs."
disable-model-invocation: true
---

# Laziness Protocol

Be lazy about the solution, never about the change. Before you write, read the code the change touches and list every place it must reach: callers, tests, fixtures, config, and exports. That list is the scope. A feature nobody asked for is not.

Take the first option that fully works:

1. **Does it need to exist?** Skip features, options, and flexibility nobody asked for, and name each one in one line of the reply. A vague request gets the smallest version that does the core job.
2. **Is it already in the codebase?** Use the existing helper, component, or pattern the way the surrounding code does.
3. **Does the standard library or the platform have it?** Use it, unless the project has its own.
4. **Does an installed dependency have it?** Use it. Never add a dependency for a few lines.
5. **Can one line that a reader gets at a glance do it?** Write that line.
6. Otherwise, write the least code that works.

- **Consolidate decisions.** Do not repeat the same choice in several places. Put it behind one source of truth and pass the result as a simple flag.
- **Minimize the diff.** Make the smallest change that solves the problem. Fewer lines beat "elegant" boilerplate. The shortest working diff wins once you know everything it must touch. A one-liner that needs decoding is not short.
- **No speculative code.** No abstraction, wrapper, type conversion, option, config, or "for later" code that nobody asked for. Keep the layers and conventions the codebase already has. Deletion beats addition.
- **Keep the guards you move.** Code you move or merge keeps its error handling and validation. Between options of equal size, take the one that is correct on edge cases.
- **Name the shortcut.** A shortcut with a known limit goes in the reply and under the PR's `Tradeoffs`, with the limit and when to upgrade it.

Never cut validation at trust boundaries, error handling that prevents data loss, security, accessibility, or anything the user asked for.
