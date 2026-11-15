from pathlib import Path

import pytest
from playwright.sync_api import BrowserContext

from utils import get_env_variable

"""
pytest-playwright gives each test a `context`; the `page` fixture is made from it.
Overriding `context` here applies the timeout to every page the test opens.
Overriding `page` fixture would only cover the one(default, main) page
"""

# scope="session" means the fixture is created once per test session, not per test function
@pytest.fixture(scope="session")
def api_token() -> str:
    env_file: Path = Path(__file__).with_name(".env")
    return get_env_variable("MY_TOKEN", env_file)


@pytest.fixture
def context(context: BrowserContext) -> BrowserContext:
    # navigation (goto, reload, go_back) waits up to 10 seconds, in milliseconds
    context.set_default_navigation_timeout(10_000)
    return context
