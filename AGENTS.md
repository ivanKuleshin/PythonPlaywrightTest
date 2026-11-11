# Repository instructions

## Communication

- Keep responses concise, while explaining basic Python and Playwright concepts when they come up; the user is learning these topics.

## Project structure and architecture

- This is a small Python package using the `src` layout: package code is in `src/pythonplaywrighttest/`.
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

Run the Playwright tests with `uv run pytest`; pytest is configured to launch browsers in headed mode by default. Run one test with `uv run pytest tests/test_example.py::test_has_title`. To use pytest's normal headless default, override the configured option with `uv run pytest -o addopts=`.

## Locators

- XPath is the main locator type. Use `page.locator("//...")` (or `xpath=...`) by default.
- Built-in Playwright locators and methods (for example `page.get_by_role(...)`, `page.get_by_text(...)`, `page.get_by_label(...)`) are also allowed when they are clearer for the case at hand.
- Keep the equivalent CSS selector as a comment when it is useful for reference.

## Repository conventions

- Keep importable Python code under `src/pythonplaywrighttest/`; preserve the console-script mapping in `pyproject.toml` when changing the CLI entry point.
- Keep Python-version requirements consistent between `pyproject.toml` and `.python-version`.
- Use `uv` for environment synchronization and project builds; `README.md` documents the repository's activation workflow.
- Use explicit type hints on variables, parameters, and return values (for example `rows: list[Locator]`, `-> list[dict[str, str]]`), even when Python could infer the type.
- Put comments on their own line above the code they describe, not at the end of the same line.
