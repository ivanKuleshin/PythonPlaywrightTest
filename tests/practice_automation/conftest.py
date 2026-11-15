from collections.abc import Generator

import pytest
from playwright.sync_api import CDPSession, Page, expect

# Playwright has no built-in throttling, so these values are sent to Chrome through the
# DevTools Protocol (CDP). Chromium only.
# Matches the DevTools "3G" preset (called "Slow 3G" before Chrome 127): 2000 ms latency,
# 400 kbit/s in each direction. CDP expects throughput in bytes per second.
_LATENCY_MS: int = 2000
_THROUGHPUT_BYTES_PER_SEC: float = 400 * 1024 / 8
# A cold-cache full load took about 20-22 s here, so this is above the 10 s project default
_TIMEOUT_MS: int = 30_000


@pytest.fixture
def throttled_spinner_page(page: Page) -> Generator[Page]:
    """
    Page on a simulated 3G connection. Opt-in: only tests that request it are throttled.
    """

    # CDP session attached to this page; the throttling applies to its requests
    cdp: CDPSession = page.context.new_cdp_session(page)
    cdp.send("Network.enable")
    cdp.send(
        "Network.emulateNetworkConditions",
        {
            "offline": False,
            "latency": _LATENCY_MS,
            "downloadThroughput": _THROUGHPUT_BYTES_PER_SEC,
            "uploadThroughput": _THROUGHPUT_BYTES_PER_SEC,
        },
    )
    # Slow networks need a longer navigation timeout than the project default (10 s)
    page.set_default_navigation_timeout(_TIMEOUT_MS)
    # expect() assertions use their own timeout, so set it separately
    expect.set_options(timeout=_TIMEOUT_MS)
    try:
        yield page
    finally:
        # Restore Playwright's default assertion timeout (5 s) even if the test fails
        expect.set_options(timeout=5_000)
