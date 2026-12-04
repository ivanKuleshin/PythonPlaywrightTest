# PythonPlaywrightTest

An **enterprise-style test automation framework (TAF)** built with Python, pytest and
Playwright.

## Purpose

The goal is to build a robust, maintainable, enterprise-grade TAF and to show best
practices for UI and API test automation: layered architecture, page objects, typed API
clients, test-data factories, reliable fixtures, reporting and CI.

To do that without depending on public websites (which can be slow, change or go offline),
the project ships its own **Hotel app** (`hotel_app/`). It is the system under test, so any
case we want to check, including custom and negative ones, can be built and verified locally,
deterministically and offline.

## The Hotel app

A small FastAPI app (UI pages plus a REST API) with no database. Start it from the
repository root and open <http://localhost:8000> (login: `admin` / `hotel-demo`):

```sh
uv run uvicorn hotel_app.main:app --port 8000
```

Pages, endpoints, business rules and settings: [hotel_app/README.md](hotel_app/README.md).

## Quick start

```sh
source activate.sh   # install dependencies, activate the environment, install the browser
make                 # static checks (ruff, pip-audit)
uv run pytest        # framework tests
```

Project structure, setup details, static checks, test commands and conventions are in
[AGENTS.md](AGENTS.md). Command references: [docs/](docs/). The earlier framework is kept,
runnable, in [.deprecated/](.deprecated/README.md).
