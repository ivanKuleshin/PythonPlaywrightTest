---
paths:
  - "src/config.py"
---

# Framework settings

- All settings (base URL, admin username and password, timeouts) live in one frozen object, for example `@dataclass(frozen=True) class Settings`, created once and imported where needed.
- Read values from environment variables, with `tests/.env` (git-ignored) loaded by `python-dotenv` as a fallback. Defaults may match the Hotel app's documented demo values (`admin` / `hotel-demo`); real secrets never live in code.
- Convert types explicitly (`int(os.environ.get(...))`). Never use `eval`.
- Never print or log secret values.
