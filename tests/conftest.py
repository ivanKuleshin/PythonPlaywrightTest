import pytest
from playwright.sync_api import BrowserContext

"""
pytest-playwright gives each test a `context`; the `page` fixture is made from it.
Overriding `context` here applies the timeout to every page the test opens.
Overriding `page` fixture would only cover the one(default, main) page
"""


@pytest.fixture
def context(context: BrowserContext) -> BrowserContext:
    # navigation (goto, reload, go_back) waits up to 10 seconds, in milliseconds
    context.set_default_navigation_timeout(10_000)
    return context
