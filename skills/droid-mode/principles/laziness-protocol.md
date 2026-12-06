# Laziness Protocol

Read the task and the code it touches first. List every place the change must reach: callers, tests, fixtures, config, exports. That is scope. Extra features are not.

Then take the first rung that fully works:

1. **Does it need to exist?** Skip features, options, and flexibility nobody asked for, and name them in one line. A vague request gets the smallest version that does the core job.
2. **Already in this codebase?** Use the helper, component, service, or pattern the way the surrounding code does.
3. **Standard library or platform feature?** Use it, unless the project has its own.
4. **Installed dependency?** Use it. Never add a dependency for a few lines.
5. **One line a reader gets at a glance?** One line.
6. **Otherwise,** the minimum code that works.

- **Consolidate decisions.** Do not repeat the same choice in several places. Put it behind one source of truth and pass the result as a simple flag.
- **Minimize the diff.** Make the smallest change that solves the problem, once you know everything it must touch. Fewer lines beat "elegant" boilerplate. A one-liner that needs decoding is not short.
- **Lazy about the solution, never about the change.** Finish every part the task needs, including the callers, tests, and fixtures the change breaks. Code you move or merge keeps its error handling and validation.
- **No speculative code.** No abstraction, wrapper, option, config, or "for later" code nobody asked for. Keep values in the form the platform already gives you.
- **Equal size, pick correct.** Between options of equal size, take the one that is correct on edge cases.
- **Never cut** validation at trust boundaries, error handling that prevents data loss, security, accessibility, or anything the user asked for.
- **Leave a check.** New non-trivial logic (a branch, a loop, a parser, money, or security) leaves one small test.
