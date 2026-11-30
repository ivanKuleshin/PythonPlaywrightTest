# Repository instructions

## Communication

- Keep responses concise, while explaining basic Python and Playwright concepts when they come up; the user is learning these topics.

## Purpose

- This is a test automation framework (TAF). Its main work is end-to-end UI tests (Playwright, pytest) and API tests, all in `tests/`.
- Targets: public practice sites (`opensource-demo.orangehrmlive.com`, `saucedemo.com`, `practice-automation.com`, `automatenow.io`, `playwright.dev`) and the GoREST API (`gorest.co.in`).
- Do not add unit tests for helper code. Tests verify the application under test; the helpers are checked through the tests that use them.

## Project structure and architecture

- TAF folder layout:

  ```text
  .
  ├── docs/                        # Project guides and command references
  ├── resources/                   # Runtime-generated resources
  │   ├── browserstates/           # Saved Playwright browser state
  │   └── reports/                 # Pytest HTML reports
  ├── src/                         # Shared helpers imported by tests
  └── tests/                       # UI and API tests
      ├── core/                    # Tests not tied to a target site
      ├── gorest/                  # GoREST API tests
      ├── jqueryui/                # jQuery UI tests
      ├── orangehrm/               # OrangeHRM UI tests
      ├── playwright_dev/          # Playwright documentation-site tests
      ├── practice_automation/     # Practice Automation UI tests
      └── saucedemo/               # SauceDemo UI tests
  ```

- Shared helpers live directly in `src/` (for example `src/utils.py`, imported in tests as `from utils import ...`). The old `src/pythonplaywrighttest/` package, including its `main()` console command, has been removed.
- `pyproject.toml` still has a `[project.scripts]` entry (`pythonplaywrighttest:main`) and `uv_build` settings from the old package layout. They no longer match the code; ask before changing them.
- Target-specific tests are grouped in `tests/orangehrm/`, `tests/gorest/`, `tests/jqueryui/`, `tests/practice_automation/`, `tests/saucedemo/`, and `tests/playwright_dev/`. Each folder holds that target's test modules and, when needed, its own `conftest.py` (for example `logged_in_page` in `tests/orangehrm/` and `api_token` in `tests/gorest/`). `tests/conftest.py` holds only the shared `context` fixture: it is overridden instead of `page` so the 10 s navigation timeout applies to every page a test opens. Tests that do not use a site (such as `tests/core/test_lambda_example.py`) stay directly in `tests/`.
- `tests/.env` holds secrets such as `MY_TOKEN`. It is git-ignored; never commit or print its values. `login_state.json` (saved browser login state) is git-ignored too.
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

Run the Playwright tests with `uv run pytest`; pytest is configured to launch browsers in headed mode by default. Run one test with `uv run pytest tests/orangehrm/test_orange.py::test_login`. Command reference: `docs/PYTEST.md`, `docs/PLAYWRIGHT.md`. To use pytest's normal headless default, override the configured option with `uv run pytest -o addopts=`. For parallel runs use `uv run pytest -n auto`; `--dist=loadfile` is preconfigured, so each test file stays on one worker, in file order.

Always run pytest from the repository root, never from inside `tests/`. The `--html` report path in `pyproject.toml` is relative to the current directory, so a run started in `tests/` writes a stray report to `tests/resources/reports/` instead of `resources/reports/`.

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

- Keep importable helper code under `src/`.
- Keep Python-version requirements consistent between `pyproject.toml` and `.python-version`.
- Use `uv` for environment synchronization and project builds; `README.md` documents the repository's activation workflow.
