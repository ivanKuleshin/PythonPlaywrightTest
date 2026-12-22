---
paths:
  - "**/*.py"
---

# Python code style

- Use explicit type hints on variables, parameters, and return values (for example `rows: list[Locator]`, `-> list[dict[str, str]]`), even when Python could infer the type.
- Prefix module-level constants and helpers used only in their own file with `_` (`_INVALID_CREDENTIALS_MESSAGE`). Leave names that other files import or use without the prefix.
- Put private (`_`) functions and methods below the public ones: helpers at the end of the module, private methods at the end of the class, so a reader sees the public code first. The one exception is a helper that is called while the file is being imported (for example inside a decorator), which must be defined above that call.
- Put comments on their own line above the code they describe, not at the end of the same line.
- Do not write comments that only restate the code, such as what an obvious line does or what a name means. Comment the reason: a non-obvious choice, a workaround, a gotcha. Short comments that split a long block into labelled groups (for example `# check username input` in a fixture) are fine.
- No magic strings: a value used in more than one place (an API path, an error message) is a named constant in one module.
