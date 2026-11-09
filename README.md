# PythonPlaywrightTest

From the repository root, sync all optional extras and dependency groups, then
activate the virtual environment in your current shell:

```sh
source activate.sh
```

Use `source`, not `sh activate.sh`, so activation affects your current shell.
The script runs `uv sync --all-extras --all-groups` before activation and stops
if syncing fails. Requires `uv` to be installed.
Run `deactivate` to exit the environment.

## Static checks

Run all checks with `make` (same as `make check`); `make fix` applies
formatting and auto-fixable lint changes. Requires `make`; see
[docs/MAKE.md](docs/MAKE.md) for how it works. Individually:

```sh
uv run ruff format --check .   # formatting (drop --check to apply)
uv run ruff check .            # Python lint rules (add --fix for auto-fixes)
uv run pip-audit               # known vulnerabilities in dependencies
```

Ruff is configured in `pyproject.toml`; `pip-audit` needs network access.

## Tests

Common pytest commands are in [docs/PYTEST.md](docs/PYTEST.md). Common
Playwright commands are in [docs/PLAYWRIGHT.md](docs/PLAYWRIGHT.md).