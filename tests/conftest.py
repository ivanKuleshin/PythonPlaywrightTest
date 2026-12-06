"""Root fixtures and hooks shared by all framework tests."""

from pathlib import Path

import pytest
from playwright.sync_api import BrowserContext, expect

from config import settings

# Short timeouts make a broken page fail fast instead of hanging for Playwright's 30 s default.
# Max wait for actions such as click() and fill().
ACTION_TIMEOUT_MS: int = 10_000
# Max wait for web-first assertions such as expect(locator).to_be_visible().
EXPECT_TIMEOUT_MS: int = 5_000

# Runs once when pytest loads this file; applies to every expect(...) in the session.
expect.set_options(timeout=EXPECT_TIMEOUT_MS)


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    """
    Anchor the HTML report and the failure artifacts to the project root.

    The paths in pyproject.toml are relative to the working directory, and an IDE runs tests
    from the test's folder. Without this, a run from the IDE writes a stray `tests/resources/`.
    """

    resources: Path = config.rootpath / "resources"
    if config.option.htmlpath:
        config.option.htmlpath = str(resources / "reports" / "pytest-report.html")
    if config.option.output:
        config.option.output = str(resources / "test-results")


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
