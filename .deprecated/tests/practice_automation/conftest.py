from collections.abc import Generator

import pytest
from playwright.sync_api import (
    Browser,
    BrowserContext,
    CDPSession,
    Page,
    Playwright,
    Route,
    expect,
)

# Chrome DevTools Protocol (CDP): the JSON-over-WebSocket API Chrome exposes so tools can
# control it. Its commands are grouped into domains, such as Network, Page, and Runtime.
# Playwright has no throttling API, so this fixture sends a CDP command to Chromium directly.
# Chromium only: Firefox and WebKit don't expose CDP.
# Reference: https://chromedevtools.github.io/devtools-protocol/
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


# WebKit has no CDP, so the delay is added per request in a route handler instead.
# This is not bandwidth throttling: every request just waits this long before it is sent.
_WEBKIT_REQUEST_DELAY_MS: int = 1500


@pytest.fixture
def webkit_spinner_page(playwright: Playwright) -> Generator[Page]:
    """
    WebKit page where every request is delayed. Opt-in: only tests that request it are delayed.
    """

    # Launched explicitly, so the test runs without the --browser flag
    # Always headed, so the spinner can be watched; this does not read the --headed option
    browser: Browser = playwright.webkit.launch(headless=False)
    # Fixed page size, so the layout is the same on every run
    context: BrowserContext = browser.new_context(viewport={"width": 1440, "height": 900})
    page: Page = context.new_page()

    def delay_request(route: Route) -> None:
        # wait_for_timeout keeps Playwright's event loop running; time.sleep would freeze it
        page.wait_for_timeout(_WEBKIT_REQUEST_DELAY_MS)
        route.continue_()

    # "**/*" matches every URL, so each request of the page is delayed
    page.route("**/*", delay_request)
    # Slow loads need a longer navigation timeout than the project default (10 s)
    page.set_default_navigation_timeout(_TIMEOUT_MS)
    # expect() assertions use their own timeout, so set it separately
    expect.set_options(timeout=_TIMEOUT_MS)
    try:
        yield page
    finally:
        # Restore Playwright's default assertion timeout (5 s) even if the test fails
        expect.set_options(timeout=5_000)
        context.close()
        browser.close()
