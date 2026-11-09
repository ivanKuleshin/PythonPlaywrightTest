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

There are currently no tests, test-runner configuration, or lint configuration in the repository, so there is no configured full-suite or single-test command. If a pytest suite is added, run an individual test with `uv run pytest path/to/test_file.py::test_name` after adding pytest to the project dependencies.

## Repository conventions

- Keep importable Python code under `src/pythonplaywrighttest/`; preserve the console-script mapping in `pyproject.toml` when changing the CLI entry point.
- Keep Python-version requirements consistent between `pyproject.toml` and `.python-version`.
- Use `uv` for environment synchronization and project builds; `README.md` documents the repository's activation workflow.
