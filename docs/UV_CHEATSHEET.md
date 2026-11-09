# uv / tox Cheat Sheet — rbs-product-passport (backend)

<!-- RBK-598: CI trigger path-filter verification, docs-only change -->
All commands run from `../../backend` unless noted. Python is pinned to **3.11** (`../backend/.python-version`,
`requires-python = ">=3.11,<3.12"` in `../backend/pyproject.toml`).

## 1. Fresh setup (first time on a new machine/clone)

```bash
cd backend
uv sync --extra dev        # creates backend/.venv (Python 3.11), installs runtime + dev deps from uv.lock
```

- `uv sync` reads `../../backend/uv.lock` (the lockfile) and installs *exactly* those pinned versions — no resolving
  happens unless the lock is stale.
- `--extra dev` pulls in the `[project.optional-dependencies].dev` group (pytest, ruff, mypy, bandit,
  pip-audit...). Without it you only get runtime deps (fastapi, uvicorn, pydantic).
- This does **not** require a pre-existing venv — uv creates `.venv` for you at the pinned Python version.

## 2. Running the app locally

```bash
cd backend
python -m uvicorn main:app --reload     # or: uv run uvicorn main:app --reload
```

`uv run <cmd>` runs `<cmd>` inside `../../backend/.venv` without you needing to `source .venv/bin/activate` first — this
is generally the safest way to invoke anything in this repo, since it can't accidentally pick up the wrong venv.

## 3. Running tests

```bash
# Primary — tox: isolated env, matches CI, includes the coverage gate (>=80%)
tox                          # runs all envs in tox.ini
tox -e py311                 # just the test env

# Plain pytest (venv already synced/active)
pytest tests/unit tests/integration -v
pytest tests/unit/test_health.py::test_read_version_matches_pyproject -v   # single test
pytest tests/unit tests/integration -v --cov=. --cov-report=term-missing --cov-fail-under=80   # with coverage, like CI

# Via uv, if you haven't synced/activated the venv yourself
uv run --extra dev pytest tests/unit tests/integration -v
```

- `tox` is slower (builds a fresh isolated venv under `.tox/`) but is the ground truth for "would CI pass."
- Plain `pytest`/`uv run pytest` is faster for iterating since it reuses `../../backend/.venv`.
- Tests run in random order (`pytest-randomly`) — a passing run today doesn't guarantee order-independence
  forever; if something fails intermittently, suspect test ordering first.

## 4. Dependency management

```bash
# Add a runtime dependency (pins exact version automatically per uv default)
uv add "somepkg==1.2.3"

# Add a dev-only dependency
uv add --optional dev "somepkg==1.2.3"

# Remove a dependency
uv remove somepkg

# Re-resolve the lockfile after manually editing pyproject.toml
uv lock

# Refresh requirements.txt from the lock (this repo's convention — see requirements.txt header)
uv export --no-hashes --no-dev --no-editable -o requirements.txt

# See what's actually installed vs. locked
uv pip list
uv tree                     # dependency tree
```

Always pin exact versions, and after any dependency change, refresh both `../../uv.lock` and `requirements.txt` —
don't let them drift.

## 5. Rebuilding / cleaning

```bash
# Recreate backend/.venv from scratch (e.g. suspect corruption, or after a Python version bump)
rm -rf .venv
uv sync --extra dev

# Force tox to rebuild its isolated envs instead of reusing cache
tox -r                      # recreate all envs
tox -r -e py311              # recreate just py311

# Nuke all local build/test artifacts
rm -rf .venv .tox .pytest_cache .coverage __pycache__ routers/__pycache__ tests/__pycache__

# Clear uv's global package cache (rarely needed — e.g. suspect a corrupted cached wheel)
uv cache clean
```

---

## Config file reference

| File | Purpose |
|---|---|
| `../../backend/pyproject.toml` | Source of truth for the backend project: name, `requires-python`, pinned runtime deps (`[project.dependencies]`), pinned dev deps (`[project.optional-dependencies].dev`), build backend (hatchling), and the `[dependency-groups].dev` extra (`tox`). |
| `../../backend/uv.lock` | Full resolved dependency graph (exact versions + hashes) that `uv sync` installs from. Auto-generated — never hand-edit; regenerate via `uv lock`. |
| `../../backend/requirements.txt` | A flat, pip-installable export of the locked runtime deps, generated via `uv export --no-hashes --no-dev --no-editable --no-emit-project -o requirements.txt`. Keep it in sync after any dependency change. |
| `../../backend/tox.ini` | Defines the reproducible CI-equivalent test/lint envs: `py311` (pytest + coverage ≥80%), `pep8` (ruff/mypy), and `security` (bandit/pip-audit). Every env installs the `dev` extra, so tool versions come from `../../pyproject.toml`. This is what `tox` / `tox -e <env>` runs. |
| `../../backend/.python-version` | Pins the Python version (`3.11`) that `uv` uses when creating `../../backend/.venv`, so `uv sync` doesn't need `--python` passed explicitly. |

---

## Quick gotchas

- **Two venvs exist in this repo**: a root-level `.venv` (repo root `../../pyproject.toml`, minimal — just `pytest`) and
  `../backend/.venv` (the real one, Python 3.11, all backend deps). Always check `echo $VIRTUAL_ENV` before running
  bare `pytest` — if it's not pointing at `../backend/.venv`, use `uv run` instead of relying on shell activation.
- `uv run <cmd>` is safer than activating a venv manually — it always resolves to the venv belonging to the
  nearest `../../pyproject.toml` from your current directory.
- `--extra dev` is required to get pytest/ruff/etc. — `uv sync` alone only installs runtime deps.
