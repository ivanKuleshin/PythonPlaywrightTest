"""Check that the CI Docker image and the locked Playwright package have the same version.

The image holds browser builds for one Playwright version only. With a different package
version, Playwright does not find them.
"""

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGE = re.compile(r"mcr\.microsoft\.com/playwright/python:v([\d.]+)-noble@sha256:[0-9a-f]{64}")


def main() -> int:
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    locked = next(p["version"] for p in lock["package"] if p["name"] == "playwright")
    images = IMAGE.findall((ROOT / ".github/workflows/ci.yml").read_text())

    if not images:
        print("ci.yml: no Playwright image pinned as python:v<version>-noble@sha256:<digest>")
        return 1
    if any(version != locked for version in images):
        print(f"ci.yml uses Playwright image {images}, but uv.lock has playwright {locked}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
