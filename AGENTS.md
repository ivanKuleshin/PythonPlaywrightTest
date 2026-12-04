# Repository instructions

## Communication

- Keep responses concise, while explaining basic Python and Playwright concepts when they come up; the user is learning these topics.

## Purpose

- Project purpose and overview: `README.md`. Tests and framework code are in `tests/` and `src/`.
- The only target is the in-house **Hotel app** in `hotel_app/` (FastAPI, in-memory store, no database). The framework must not depend on public web resources. Any case, including custom and negative ones, is verified against the Hotel app.
- Do not add unit tests for helper code. Tests verify the application under test; the helpers are checked through the tests that use them.

## Hotel app

- Start it as described in `README.md`; add `--reload` while developing. API docs are at `/docs`. Override the demo login with `HOTEL_ADMIN_USER` and `HOTEL_ADMIN_PASSWORD`; `HOTEL_LATENCY_MS` adds delay to `/api` calls.
- UI pages: `/login`, `/admin/rooms`. API under `/api`: `auth/login`, `auth/logout`, `rooms` (GET list and by id; POST, PUT, DELETE need auth), `bookings` (GET and DELETE need auth; POST is open), `health`.
- Business rules: unique room numbers (1–10 characters: letters, digits, `-`); room type is one of Single, Double, Twin, Family, Suite; price is an integer from 1 to 10,000; booking guest name is 2–60 characters; checkout must be after checkin; overlapping bookings of one room return 409 (back-to-back stays are allowed); a room with bookings cannot be deleted (409); a missing or invalid token returns 401; invalid data returns 422.
- Data lives in memory and is lost when the app stops. Tests must create the data they need and clean it up.
- Tests must treat the app as an independent oracle: do not import app code into tests; copy spec values (such as room types) instead.

## Project structure and architecture

- Folder layout:

  ```text
  .
  ├── .deprecated/                 # Legacy framework: own pytest.ini, src/, tests/ (see its README)
  ├── docs/                        # Project guides and command references
  ├── hotel_app/                   # System under test: main.py (API and pages), static/
  ├── resources/                   # Runtime-generated resources (reports, browser state)
  │   ├── browserstates/
  │   └── reports/
  ├── src/                         # Framework code (planned: pages/, api/, data/, config)
  └── tests/                       # Framework tests (planned: api/, ui/, e2e/)
  ```

- `src/` and `tests/` are the new framework's folders and are still to be built. Target layering: tests call page objects and an API client; tests never contain raw selectors or raw HTTP calls; data comes from factories.
- `.deprecated/` is a self-contained legacy framework against public practice sites and GoREST. Do not extend it. Its old instructions are in `.deprecated/AGENTS.md`. Run it with `uv run pytest .deprecated/tests`; `uv run pytest` skips it (`testpaths = ["tests"]` in `pyproject.toml`).
- `.deprecated/tests/.env` (git-ignored) holds the legacy `MY_TOKEN`. Never commit or print secret values. `login_state.json` (saved browser login state) is git-ignored too.
- `pyproject.toml` is the project configuration and build source of truth. It requires Python 3.14 and uses `uv_build`; `.python-version` also pins 3.14. It still has a `[project.scripts]` entry (`pythonplaywrighttest:main`) and `uv_build` settings from an old package layout that no longer match the code; ask before changing them.

## Setup (required)

Before running tests or static checks, and again after changing dependencies or the Playwright version, run this from the repository root:

```sh
source activate.sh
```

It must be sourced (not `sh activate.sh`), because the script uses `return` and activates the virtual environment in the current shell. It does three things in order and stops at the first failure:

1. `uv sync --all-extras --all-groups` installs all dependencies, including the `dev` group (ruff, pip-audit), and creates the root `.venv`.
2. Activates `.venv`; it fails if `.venv/bin/activate` is missing (usually a sign the script was not run from the repository root).
3. `playwright install chromium` downloads the browser build the pinned Playwright version expects. Playwright does not download it on upgrade, so tests fail until this step is re-run after a version bump.

Requires `uv` to be installed.

## Tests and linting

Static checks (ruff config lives in `pyproject.toml`; tools are in the `dev` dependency group). `make` (or `make check`) runs all three; `make fix` applies formatting and auto-fixable lint changes (see `docs/MAKE.md`):

```sh
uv run ruff format --check .
uv run ruff check .
uv run pip-audit
```

Run the framework tests with `uv run pytest` from the repository root. Pytest is configured to launch browsers in headed mode by default; for the normal headless default, override with `uv run pytest -o addopts=`. For parallel runs use `uv run pytest -n auto` (`--dist=loadfile` is preconfigured, so each test file stays on one worker). Command reference: `docs/PYTEST.md`, `docs/PLAYWRIGHT.md`.

Always run pytest from the repository root, never from inside `tests/`: the `--html` report path is relative to the current directory.

## Locators

- XPath is the main locator type. Use `page.locator("//...")` (or `xpath=...`) by default.
- Built-in Playwright locators and methods (for example `page.get_by_role(...)`, `page.get_by_text(...)`, `page.get_by_label(...)`) are also allowed when they are clearer for the case at hand.
- Keep the equivalent CSS selector as a comment when it is useful for reference.
- Selectors live only in page objects (`src/pages/`); see `.claude/rules/page-objects.md`.

## Repository conventions

- File-specific rules live in `.claude/rules/`: `tests.md` (everything under `tests/`), `page-objects.md` (`src/pages/`) and `python-style.md` (all Python files).
- Keep importable helper code under `src/`.
- Keep Python-version requirements consistent between `pyproject.toml` and `.python-version`.
- Use `uv` for environment synchronization and project builds; the activation workflow is in the Setup section above.
