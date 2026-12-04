"""Root fixtures and hooks shared by all framework tests."""

from pathlib import Path

import pytest
from playwright.sync_api import BrowserContext, expect

# Folder name under tests/ -> marker applied to every test in it.
LAYER_MARKERS: dict[str, str] = {"api": "api", "ui": "ui", "e2e": "e2e"}

# Short timeouts make a broken page fail fast instead of hanging for Playwright's 30 s default.
ACTION_TIMEOUT_MS: int = 10_000
EXPECT_TIMEOUT_MS: int = 5_000

expect.set_options(timeout=EXPECT_TIMEOUT_MS)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """
    Add the api/ui/e2e marker from the test's folder, so `-m ui` selects tests/ui/
    """

    tests_root: Path = Path(__file__).parent
    for item in items:
        # Items from other paths (for example `pytest tests .deprecated/tests`) get no marker.
        if not item.path.is_relative_to(tests_root):
            continue
        layer: str = item.path.relative_to(tests_root).parts[0]
        marker: str | None = LAYER_MARKERS.get(layer)
        if marker is not None:
            item.add_marker(marker)


@pytest.fixture
def context(context: BrowserContext) -> BrowserContext:
    """
    Wrap pytest-playwright's fresh per-test context and shorten its action timeout
    """

    context.set_default_timeout(ACTION_TIMEOUT_MS)
    return context
