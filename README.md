# PythonPlaywrightTest

An **enterprise-style test automation framework (TAF)** built with Python, pytest and
Playwright.

## Purpose

The goal is to build a robust, maintainable, enterprise-grade TAF and to show best
practices for UI and API test automation: layered architecture, page objects, typed API
clients, test-data builders, reliable fixtures, reporting and CI.

To do that without depending on public websites (which can be slow, change or go offline),
the project ships its own **Hotel app** (`hotel_app/`). It is the system under test, so any
case we want to check, including custom and negative ones, can be built and verified locally,
deterministically and offline.

## Platform support

Local development is **macOS-only**:

- `activate.sh` uses POSIX shell and macOS `.venv/bin/activate`.
- The macOS WebKit markers in `src/api/constants/known_issues.py` do not apply on Windows or Linux.
- CI uses Ubuntu.

## The Hotel app

A small FastAPI app (UI pages plus a REST API) with no database. It is a **standalone
project** with its own `pyproject.toml`, lock file and `.venv`; it shares nothing with the test
framework and could be moved to its own repository. The tests treat it as a black box and talk
to it only over HTTP. Start it and open <http://127.0.0.1:8765> (login: `admin` / `hotel-demo`):

```sh
cd hotel_app
uv sync
uv run uvicorn hotel_app.main:app --port 8765
```

If the framework's root `.venv` is active, uv warns that `VIRTUAL_ENV` does not match and uses
`hotel_app/.venv` anyway; run `deactivate` first to avoid the warning. The tests expect the app
on `http://127.0.0.1:8765` (override with `HOTEL_BASE_URL`), which is where the
`run-hotel-app` skill starts it.

Pages, endpoints, business rules and settings: [hotel_app/README.md](hotel_app/README.md).

## Framework architecture

Tests use reusable framework code to interact with the Hotel app through Playwright.
Fixtures prepare test data and clean it up; the app is accessed only over HTTP.

![Diagram of the test automation framework, Playwright, and the Hotel app](docs/images/taf-architecture.jpg)

## Quick start

```sh
source activate.sh   # framework: install dependencies, activate the environment, install the browser
# For WebKit instead: source activate.sh webkit
make                 # static checks (ruff, pip-audit for the framework and the app)

# The tests need a running Hotel app (a separate project with its own .venv):
env -u VIRTUAL_ENV uv sync --directory hotel_app
uv run python .claude/skills/run-hotel-app/driver.py start   # http://127.0.0.1:8765

uv run pytest        # framework tests
```

The same with `make` (see [docs/MAKE.md](docs/MAKE.md)):

```sh
make setup       # install dependencies and both browsers
make app-start   # start the Hotel app
make test-all    # desktop Chromium and WebKit, Pixel 7, iPhone 15 (WebKit and Chromium)
make app-stop    # stop the app
```

## CI and browsers

GitHub Actions builds the app, runs static checks, then runs the UI tests in parallel with one HTML
report. The `empty_state` tests run alongside the others because they isolate the room list in their
browser page. Every test runs on **one browser per run**: Chromium by default, or
WebKit (Safari's engine) when you start the workflow by hand and pick it. Locally, run
`make test-webkit`.

Tests can also emulate phones (Pixel 7 on Chromium, iPhone 15 on WebKit or Chromium) with
`--device`, locally or in a manual CI run. See "Mobile emulation" in [AGENTS.md](AGENTS.md).

```mermaid
flowchart LR
    Build["Build Hotel app"] --> Checks["Run static checks"]
    Checks --> UI["Run UI tests in parallel, including empty-state tests"]
    UI --> Artifacts["Upload the report, logs, and failure artifacts"]
```

Project structure, setup details, CI, test commands and conventions are in
[AGENTS.md](AGENTS.md). Learning materials and command references: [docs/](docs/).
The earlier framework is kept, runnable, in [.deprecated/](.deprecated/README.md).
