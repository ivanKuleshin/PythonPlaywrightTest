# Repository instructions

## Communication

- Keep responses concise, while explaining basic Python and Playwright concepts when they come up; the user is learning these topics.
- Use simple language and be clear, do not produce a lot of text at once. If the user asks for more details, provide them in a follow-up.

## Purpose

- Project purpose and overview: `README.md`. Tests and framework code are in `tests/` and `src/`.
- The only target is the in-house **Hotel app** in `hotel_app/` (FastAPI, in-memory store, no database). The framework must not depend on public web resources. Any case, including custom and negative ones, is verified against the Hotel app.
- Do not add unit tests for helper code. Tests verify the application under test; the helpers are checked through the tests that use them.

## Hotel app

- Pages, API endpoints, business rules, settings and the start command are in `hotel_app/README.md`. Read it before writing tests; it is the spec the tests check against.
- Data lives in memory and is lost when the app stops. Tests must create the data they need and clean it up.
- The app is a **standalone uv project** (`hotel_app/pyproject.toml`, own `uv.lock` and `.venv`, code in `hotel_app/src/hotel_app/`). It must stay movable to another repository: never make it depend on the framework, and never add its dependencies (fastapi, uvicorn) to the root `pyproject.toml`. Run its commands from inside `hotel_app/` (or with `env -u VIRTUAL_ENV uv run --directory hotel_app ...`).
- Black-box testing: tests and `src/` reach the app only over HTTP and never import from `hotel_app` (ruff `TID251` enforces this). Copy spec values (such as room types) from `hotel_app/README.md` instead.

## Project structure and architecture

- Folder layout:

  ```text
  .
  ├── .deprecated/                 # Legacy framework: own pytest.ini, src/, tests/ (see its README)
  ├── docs/                        # Project guides and command references
  ├── hotel_app/                   # System under test: standalone uv project, code in src/hotel_app/ (see its README.md)
  ├── resources/                   # Runtime-generated, git-ignored (reports, traces, browser state, app logs)
  │   ├── browserstates/
  │   ├── reports/
  │   ├── run-hotel-app/           # App log and pid file from the run-hotel-app skill
  │   └── test-results/            # Traces and screenshots of failed tests
  ├── src/                         # Framework code (api/, pages/, assertions/; planned: data/)
  └── tests/                       # Framework tests (planned: api/, ui/, e2e/)
  ```

- `src/` and `tests/` are the new framework's folders and are still to be built. Target layering: tests call page objects and an API client; tests never contain raw selectors or raw HTTP calls; data comes from factories. The API client is one class per endpoint in `src/api/` on Playwright's `APIRequestContext` (no `requests`/`httpx`), and every path is in `src/api/endpoints.py` (see `.claude/rules/api-client.md`).
- `.deprecated/` is a self-contained legacy framework against public practice sites and GoREST. Do not extend it. Its old instructions are in `.deprecated/AGENTS.md`. Run it with `uv run pytest .deprecated/tests`; `uv run pytest` skips it (`testpaths = ["tests"]` in `pyproject.toml`).
- `.deprecated/tests/.env` (git-ignored) holds the legacy `MY_TOKEN`. Never commit or print secret values. `login_state.json` (saved browser login state) is git-ignored too.
- `pyproject.toml` is the project configuration and build source of truth. It requires Python 3.14 and uses `uv_build`; `.python-version` also pins 3.14. It still has a `[project.scripts]` entry (`pythonplaywrighttest:main`) and `uv_build` settings from an old package layout that no longer match the code; ask before changing them.

## Setup (required)

Before running tests or static checks, and again after changing dependencies or the Playwright version, run this from the repository root:

```sh
source activate.sh
```

It must be sourced (not `sh activate.sh`), because the script uses `return` and activates the virtual environment in the current shell. It does three things in order and stops at the first failure:

1. `uv sync --all-extras --all-groups` installs the framework's dependencies, including the `dev` group (ruff, pip-audit), and creates the root `.venv`. It does not install the Hotel app; that is `env -u VIRTUAL_ENV uv sync --directory hotel_app` (see the `run-hotel-app` skill).
2. Activates `.venv`; it fails if `.venv/bin/activate` is missing (usually a sign the script was not run from the repository root).
3. `playwright install chromium` downloads the browser build the pinned Playwright version expects. Playwright does not download it on upgrade, so tests fail until this step is re-run after a version bump.

Requires `uv` to be installed.

## Tests and linting

Static checks (ruff config lives in `pyproject.toml`; tools are in the `dev` dependency group). `make` (or `make check`) runs all three; `make fix` applies formatting and auto-fixable lint changes (see `docs/MAKE.md`):

```sh
uv run ruff format --check .
uv run ruff check .
uv run pip-audit
env -u VIRTUAL_ENV uv run --directory hotel_app pip-audit   # the Hotel app's own dependencies
```

Run the framework tests with `uv run pytest` from the repository root. Pytest is configured to launch browsers in headed mode by default; for the normal headless default, override with `uv run pytest -o addopts=`. For parallel runs use `uv run pytest -n auto` (`--dist=loadfile` is preconfigured, so each test file stays on one worker). Command reference: `docs/PYTEST.md`, `docs/PLAYWRIGHT.md`.

Run pytest from the repository root when you can. The `--html` and `--output` paths in `pyproject.toml` are relative, so `pytest_configure` in `tests/conftest.py` anchors them to the root `resources/` folder; a run from an IDE (working directory `tests/`) therefore does not create a stray `tests/resources/`.

- Tests must be parallel-safe: all xdist workers share one running Hotel app. The rules are in `.claude/rules/tests.md` (Parallel safety).
- Markers are strict. `api`, `ui` and `e2e` come from the test folder; `smoke` and `regression` are set by hand. Select with `-m`, for example `uv run pytest -m "smoke and ui"`.
- On failure, traces and screenshots go to `resources/test-results/` (git-ignored, one folder per test). Never commit generated reports or test results.
- Ruff bans `time.sleep` (rule `TID251`).

## Locators

- Order of preference: `page.get_by_role(...)`, `page.get_by_label(...)`, `page.get_by_test_id(...)`, then XPath (`page.locator("//...")`) when none of those identifies the element.
- Keep the equivalent CSS selector as a comment next to an XPath when it is useful for reference.
- Selectors live only in page objects (`src/pages/`); see `.claude/rules/page-objects.md`.

## Repository conventions

- File-specific rules live in `.claude/rules/`: `tests.md` (everything under `tests/`), `page-objects.md` (`src/pages/`), `assertions.md` (`src/assertions/`), `api-client.md` (`src/api/`), `test-data.md` (`src/data/`), `config.md` (`src/config.py`) and `python-style.md` (all Python files).
- Keep importable helper code under `src/`. `pytest` puts `src/` on the import path (`pythonpath = ["src"]`), so import as `from config import settings` and `from pages.login_page import LoginPage`, not `from src....`.
- Python basics used in the project (dunder methods, decorators, dataclasses, variable scope) are explained in `docs/PYTHON.md`; Pydantic models in `docs/PYDANTIC.md`.
- Keep Python-version requirements consistent between `pyproject.toml` and `.python-version`.
- Use `uv` for environment synchronization and project builds; the activation workflow is in the Setup section above.
