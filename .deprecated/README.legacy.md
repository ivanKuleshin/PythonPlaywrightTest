# Legacy README (previous project description)

Kept for reference; see `README.md` in this folder for how to run the legacy tests.

A test automation framework (TAF) built with Python, pytest, and Playwright. It
contains end-to-end UI tests against public practice websites and API tests
against the GoREST API. 

## Setup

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

The GoREST API test reads its bearer token from `.deprecated/tests/.env`. Create that file
with your own token (do not commit it):

```dotenv
MY_TOKEN=your_token_here
```