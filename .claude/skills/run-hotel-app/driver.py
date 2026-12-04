"""Start, stop or check the Hotel app server in the background.

Run from the repository root:

    uv run python .claude/skills/run-hotel-app/driver.py start|stop|status [--port 8765]
"""

import argparse
import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT: Path = Path(__file__).resolve().parents[3]
# The Hotel app is a standalone uv project with its own .venv (see SKILL.md, Build).
APP_DIR: Path = ROOT / "hotel_app"
OUT: Path = ROOT / "resources" / "run-hotel-app"


def is_up(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=2) as resp:
            return resp.status == 200
    except OSError:
        return False


def start(port: int) -> None:
    if is_up(port):
        print(f"already running on http://127.0.0.1:{port}")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    log: Path = OUT / f"server-{port}.log"
    uvicorn: Path = APP_DIR / ".venv/bin/uvicorn"
    if not uvicorn.exists():
        sys.exit(
            f"{uvicorn} not found; run `env -u VIRTUAL_ENV uv sync --directory hotel_app` first"
        )
    # uvicorn from the app's .venv directly, in its own process group, so `stop` can kill it.
    command: list[str] = [
        str(uvicorn),
        "hotel_app.main:app",
        "--port",
        str(port),
    ]
    with log.open("w") as handle:
        process: subprocess.Popen[bytes] = subprocess.Popen(
            command, cwd=APP_DIR, stdout=handle, stderr=subprocess.STDOUT, start_new_session=True
        )
    (OUT / f"server-{port}.pid").write_text(str(process.pid))
    deadline: float = time.monotonic() + 30
    while time.monotonic() < deadline:
        if is_up(port):
            print(f"running on http://127.0.0.1:{port} (pid {process.pid}); log: {log}")
            return
        if process.poll() is not None:
            sys.exit(f"server exited with code {process.returncode}; see {log}")
        time.sleep(0.3)
    sys.exit(f"server did not start within 30 s; see {log}")


def stop(port: int) -> None:
    pid_file: Path = OUT / f"server-{port}.pid"
    if not pid_file.exists():
        print(f"no server started by this script on port {port}")
        return
    pid: int = int(pid_file.read_text())
    try:
        os.killpg(pid, signal.SIGTERM)
        print(f"stopped pid {pid}")
    except ProcessLookupError:
        print(f"pid {pid} was already gone")
    pid_file.unlink()


def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["start", "stop", "status"])
    parser.add_argument("--port", type=int, default=8765)
    args: argparse.Namespace = parser.parse_args()
    if args.command == "start":
        start(args.port)
    elif args.command == "stop":
        stop(args.port)
    else:
        print("up" if is_up(args.port) else "down")


if __name__ == "__main__":
    main()
