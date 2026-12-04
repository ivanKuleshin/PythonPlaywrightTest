# Legacy framework instructions

These are the former repository-wide instructions, kept for the legacy framework in `.deprecated/`. The current instructions are in the root `AGENTS.md`. Paths below are written from the repository root; run the legacy tests with `uv run pytest .deprecated/tests` (it has its own `.deprecated/pytest.ini`).

## Communication

- Keep responses concise, while explaining basic Python and Playwright concepts when they come up; the user is learning these topics.

## Purpose

- This was a test automation framework (TAF) against public practice sites (`opensource-demo.orangehrmlive.com`, `saucedemo.com`, `practice-automation.com`, `automatenow.io`, `playwright.dev`) and the GoREST API (`gorest.co.in`). Its main work is end-to-end UI tests (Playwright, pytest) and API tests, all in `.deprecated/tests/`.
- Do not add unit tests for helper code. Tests verify the application under test; the helpers are checked through the tests that use them.

## Project structure and architecture

- TAF folder layout:

  ```text
  .
  ├── docs/                        # Project guides and command references
  ├── resources/                   # Runtime-generated resources
  │   ├── browserstates/           # Saved Playwright browser state
  │   └── reports/                 # Pytest HTML reports
  ├── .deprecated/src/                         # Shared helpers imported by tests
  └── .deprecated/tests/                       # UI and API tests
      ├── core/                    # Tests not tied to a target site
      ├── gorest/                  # GoREST API tests
      ├── jqueryui/                # jQuery UI tests
      ├── orangehrm/               # OrangeHRM UI tests
      ├── playwright_dev/          # Playwright documentation-site tests
      ├── practice_automation/     # Practice Automation UI tests
      └── saucedemo/               # SauceDemo UI tests
  ```

- The notes below about `.deprecated/src/` and `.deprecated/tests/` describe the legacy framework, now under `.deprecated/src/` and `.deprecated/tests/` (`.deprecated/tests/.env` holds `MY_TOKEN`). The new framework's `.deprecated/src/` and `.deprecated/tests/` are still to be built.
- Shared helpers live directly in `.deprecated/src/` (for example `.deprecated/src/utils.py`, imported in tests as `from utils import ...`). The old `.deprecated/src/pythonplaywrighttest/` package, including its `main()` console command, has been removed.
- `pyproject.toml` still has a `[project.scripts]` entry (`pythonplaywrighttest:main`) and `uv_build` settings from the old package layout. They no longer match the code; ask before changing them.
- Target-specific tests are grouped in `.deprecated/tests/orangehrm/`, `.deprecated/tests/gorest/`, `.deprecated/tests/jqueryui/`, `.deprecated/tests/practice_automation/`, `.deprecated/tests/saucedemo/`, and `.deprecated/tests/playwright_dev/`. Each folder holds that target's test modules and, when needed, its own `conftest.py` (for example `logged_in_page` in `.deprecated/tests/orangehrm/` and `api_token` in `.deprecated/tests/gorest/`). `.deprecated/tests/conftest.py` holds only the shared `context` fixture: it is overridden instead of `page` so the 10 s navigation timeout applies to every page a test opens. Tests that do not use a site (such as `.deprecated/tests/core/test_lambda_example.py`) stay directly in `.deprecated/tests/`.
- `.deprecated/tests/.env` holds secrets such as `MY_TOKEN`. It is git-ignored; never commit or print its values. `login_state.json` (saved browser login state) is git-ignored too.
- `pyproject.toml` is the project configuration and build source of truth. It requires Python 3.14 and uses `uv_build`; `.python-version` also pins 3.14.

## Setup (required)

Before running tests or static checks, and again after changing dependencies or the Playwright version, run this from the repository root:

```sh
source activate.sh
```

It must be sourced (not `sh activate.sh`), because the script uses `return` and activates the virtual environment in the current shell. It does three things in order and stops at the first failure:

1. `uv sync --all-extras --all-groups` installs all dependencies, including the `dev` group (ruff, pip-audit), and creates the root `.venv`.
2. Activates `.venv`; it fails if `.venv/bin/activate` is missing (usually a sign the script was not run from the repository root).
3. `playwright install chromium` downloads the browser build the pinned Playwright version expects. Playwright does not download it on upgrade, so tests fail until this step is re-run after a version bump.

Requires `uv` to be installed. `README.md` describes the same workflow.

## Tests and linting

Static checks (ruff config lives in `pyproject.toml`; tools are in the `dev` dependency group). `make` (or `make check`) runs all three; `make fix` applies formatting and auto-fixable lint changes (see `docs/MAKE.md`):

```sh
uv run ruff format --check .
uv run ruff check .
uv run pip-audit
```

Run the Playwright tests with `uv run pytest`; pytest is configured to launch browsers in headed mode by default. Run one test with `uv run pytest .deprecated/tests/orangehrm/test_orange.py::test_login`. Command reference: `docs/PYTEST.md`, `docs/PLAYWRIGHT.md`. To use pytest's normal headless default, override the configured option with `uv run pytest -o addopts=`. For parallel runs use `uv run pytest -n auto`; `--dist=loadfile` is preconfigured, so each test file stays on one worker, in file order.

Always run pytest from the repository root, never from inside `.deprecated/tests/`. The `--html` report path in `pyproject.toml` is relative to the current directory, so a run started in `.deprecated/tests/` writes a stray report to `.deprecated/tests/resources/reports/` instead of `resources/reports/`.

## Locators

- XPath is the main locator type. Use `page.locator("//...")` (or `xpath=...`) by default.
- Built-in Playwright locators and methods (for example `page.get_by_role(...)`, `page.get_by_text(...)`, `page.get_by_label(...)`) are also allowed when they are clearer for the case at hand.
- Keep the equivalent CSS selector as a comment when it is useful for reference.

## Test conventions

- Every test function has a docstring. Put the opening and closing `"""` on their own lines, with a short description of what the test checks between them, like this:

  ```python
  def test_get_users(playwright: Playwright, api_token: str) -> None:
      """
      Test the GET /users endpoint of the GoRest API using Playwright
      """

      request: APIRequestContext = playwright.request.new_context()
  ```

- Insert a blank line between the docstring and the first line of test code.

## Repository conventions

- Keep importable helper code under `.deprecated/src/`.
- Keep Python-version requirements consistent between `pyproject.toml` and `.python-version`.
- Use `uv` for environment synchronization and project builds; `README.md` documents the repository's activation workflow.
