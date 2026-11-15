---
paths:
  - "**/*.py"
---

# Python code style

- Use explicit type hints on variables, parameters, and return values (for example `rows: list[Locator]`, `-> list[dict[str, str]]`), even when Python could infer the type.
- Put comments on their own line above the code they describe, not at the end of the same line.
