---
paths:
  - "src/config.py"
---

# Framework settings

- All settings (base URL, admin username and password, timeouts) live in one frozen object, for example `@dataclass(frozen=True) class Settings`, created once and imported where needed.
- The base URL is `HOTEL_BASE_URL`, default `http://127.0.0.1:8765` (the port the `run-hotel-app` skill starts the app on). Use this one value for both API calls and the browser.
- Read values from environment variables. `tests/.env` (git-ignored) is loaded by `python-dotenv` with `override=True`, so a value in that file wins over a real environment variable, and a variable missing from the file falls back to the environment, then to the default. Defaults may match the Hotel app's documented demo values (`admin` / `hotel-demo`); real secrets never live in code.
- Convert types explicitly (`int(os.environ.get(...))`). Never use `eval`.
- Never print or log secret values.
