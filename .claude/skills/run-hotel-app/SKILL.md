---
name: run-hotel-app
description: Build, start and stop the Hotel app (FastAPI backend + static HTML/JS frontend in hotel_app/). Use when asked to build, run, launch, start or stop the hotel app.
---

Run all commands from the repository root.

## Build

The frontend is static HTML/CSS/JS served by FastAPI, so there is no separate frontend build.
The app is a standalone uv project; this installs its dependencies into `hotel_app/.venv`
(separate from the test framework's root `.venv`):

```sh
env -u VIRTUAL_ENV uv sync --directory hotel_app
```

## Run

```sh
uv run python .claude/skills/run-hotel-app/driver.py start    # background, waits until /api/health answers
uv run python .claude/skills/run-hotel-app/driver.py status   # up / down
uv run python .claude/skills/run-hotel-app/driver.py stop
```

- Opens on <http://127.0.0.1:8765> (login `admin` / `hotel-demo`). Use `--port N` to change the port.
- The log is written to `resources/run-hotel-app/server-<port>.log`.
- `stop` kills only a server this script started.

Run it in the foreground instead (Ctrl-C to stop):

```sh
env -u VIRTUAL_ENV uv run --directory hotel_app uvicorn hotel_app.main:app --port 8765 --reload
```

## Gotchas

- Port 8000 is often already used by your own uvicorn (for example one started from PyCharm), so the script defaults to 8765.
- The script runs `hotel_app/.venv/bin/uvicorn` directly, not through `uv run`, so `stop` kills the server itself. Run the Build step first so that `.venv` exists.
- `env -u VIRTUAL_ENV` runs uv without the root `.venv` that `source activate.sh` activated. Without it uv
  warns `VIRTUAL_ENV=... does not match the project environment path`, though it still uses `hotel_app/.venv`.
