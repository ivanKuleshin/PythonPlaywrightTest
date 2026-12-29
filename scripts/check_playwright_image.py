"""Check that the CI Playwright image and the locked Playwright package have the same version."""

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    locked = next(p["version"] for p in lock["package"] if p["name"] == "playwright")
    ci = (ROOT / ".github/workflows/ci.yml").read_text()
    image = re.search(r"playwright/python:v([\d.]+)", ci)
    image_version = image[1] if image else "not found"

    if image_version != locked:
        print(f"Playwright versions differ: ci.yml image {image_version}, uv.lock {locked}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
