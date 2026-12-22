"""Hooks and browser fixtures shared by all framework tests."""

from pathlib import Path

import pytest
from playwright.sync_api import BrowserContext, expect
from pytest_playwright.pytest_playwright import CreateContextCallback

from config import settings

# Short timeouts make a broken page fail fast instead of hanging for Playwright's 30 s default.
# Max wait for actions such as click() and fill().
ACTION_TIMEOUT_MS: int = 10_000
# Max wait for web-first assertions such as expect(locator).to_be_visible().
EXPECT_TIMEOUT_MS: int = 5_000

# Test folders whose name is also a marker registered in pyproject.toml.
_LAYER_MARKERS: tuple[str, ...] = ("api", "ui", "e2e")

# The relative defaults from `addopts` in pyproject.toml; `pytest_configure` moves only these.
_DEFAULT_HTML: str = "resources/reports/pytest-report.html"
_DEFAULT_OUTPUT: str = "resources/playwright-results"

# Runs once when pytest loads this file; applies to every expect(...) in the session.
expect.set_options(timeout=EXPECT_TIMEOUT_MS)


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    """
    Anchor the HTML report and the failure artifacts to the project root.

    The paths in pyproject.toml are relative to the working directory, and an IDE runs tests
    from the test's folder. Without this, a run from the IDE writes a stray `tests/resources/`.
    A path given on the command line (`--html`, `--output`) is kept, so parallel CI jobs can
    write to separate folders; only the default values are moved.
    """

    resources: Path = config.rootpath / "resources"
    if config.option.htmlpath and str(config.option.htmlpath) == _DEFAULT_HTML:
        config.option.htmlpath = str(resources / "reports" / "pytest-report.html")
    if config.option.output and str(config.option.output) == _DEFAULT_OUTPUT:
        config.option.output = str(resources / "playwright-results")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """
    Mark each test with its layer (`api`, `ui` or `e2e`) from the folder it lives in
    """

    tests_dir: Path = config.rootpath / "tests"
    for item in items:
        if not item.path.is_relative_to(tests_dir):
            continue
        # tests/ui/login_page/test_login.py -> "ui"
        layer: str = item.path.relative_to(tests_dir).parts[0]
        if layer in _LAYER_MARKERS:
            item.add_marker(layer)


@pytest.fixture(scope="session")
def base_url() -> str:
    """
    Override pytest-playwright's base_url so page.goto("/login") opens the Hotel app
    """

    return settings.base_url


@pytest.fixture
def context(context: BrowserContext) -> BrowserContext:
    """
    Wrap pytest-playwright's fresh per-test context and shorten its action timeout
    """

    context.set_default_timeout(ACTION_TIMEOUT_MS)
    return context


@pytest.fixture
def second_context(new_context: CreateContextCallback) -> BrowserContext:
    """
    Another browser session with its own cookies, for tests with two signed-in users
    """

    second_context: BrowserContext = new_context()
    second_context.set_default_timeout(ACTION_TIMEOUT_MS)
    return second_context
