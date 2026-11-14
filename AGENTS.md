# Repository instructions

## Communication

- Keep responses concise, while explaining basic Python and Playwright concepts when they come up; the user is learning these topics.

## Purpose

- This is a test automation framework (TAF). Its main work is end-to-end UI tests (Playwright, pytest) and API tests, all in `tests/`.
- Targets: public practice sites (`opensource-demo.orangehrmlive.com`, `saucedemo.com`, `practice-automation.com`, `automatenow.io`, `playwright.dev`) and the GoREST API (`gorest.co.in`).
- Do not add unit tests for helper code. Tests verify the application under test; the helpers are checked through the tests that use them.

## Project structure and architecture

- The Python package is minimal and uses the `src` layout: package code is in `src/pythonplaywrighttest/`. Helpers such as `utils.py` live there.
- `tests/` holds the test modules and `tests/conftest.py`, which defines shared fixtures (for example `api_token` and the `context` timeout).
- `tests/.env` holds secrets such as `MY_TOKEN`. It is git-ignored; never commit or print its values.
- `src/pythonplaywrighttest/__init__.py` defines `main()`, which is exposed as the `pythonplaywrighttest` console command by the `[project.scripts]` entry in `pyproject.toml`.
- `pyproject.toml` is the project configuration and build source of truth. It requires Python 3.14 and uses `uv_build`; `.python-version` also pins 3.14.
- `activate.sh` syncs the project with `uv sync --all-extras --all-groups` and activates the root `.venv`. Run it from the repository root with `source activate.sh`, as described in `README.md`.

## Build and run

```sh
uv build
uv run pythonplaywrighttest
```

## Tests and linting

Static checks (ruff config lives in `pyproject.toml`; tools are in the `dev` dependency group):

```sh
uv run ruff format --check .
uv run ruff check .
uv run pip-audit
```

Run the Playwright tests with `uv run pytest`; pytest is configured to launch browsers in headed mode by default. Run one test with `uv run pytest tests/test_orange.py::test_login`. Command reference: `docs/PYTEST.md`, `docs/PLAYWRIGHT.md`. To use pytest's normal headless default, override the configured option with `uv run pytest -o addopts=`.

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

- Keep importable Python code under `src/pythonplaywrighttest/`; preserve the console-script mapping in `pyproject.toml` when changing the CLI entry point.
- Keep Python-version requirements consistent between `pyproject.toml` and `.python-version`.
- Use `uv` for environment synchronization and project builds; `README.md` documents the repository's activation workflow.
- Use explicit type hints on variables, parameters, and return values (for example `rows: list[Locator]`, `-> list[dict[str, str]]`), even when Python could infer the type.
- Put comments on their own line above the code they describe, not at the end of the same line.
