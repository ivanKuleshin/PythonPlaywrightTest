import re
import time

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.smoke
def test_has_title(page: Page):
    page.goto("https://playwright.dev/")

    # Expect a title "to contain" a substring.
    expect(page).to_have_title(re.compile("Playwright"))

    time.sleep(3)


def test_get_started_link(page: Page):
    page.goto("https://playwright.dev/")

    # Click the get started link.
    page.get_by_role("link", name="Get started").click()

    # Expects page to have a heading with the name of Installation.
    expect(page.get_by_role("heading", name="Installation")).to_be_visible()

    time.sleep(3)


def test_playwright_codegen_manual(page: Page) -> None:
    page.goto("https://playwright.dev/")

    expect(page.get_by_role("link", name="Get started")).to_be_visible()
    page.get_by_role("link", name="Get started").click()

    expect(page.get_by_role("heading", name="HTML Test ReportsDirect link")).to_be_visible()
    page.get_by_role("heading", name="HTML Test ReportsDirect link").scroll_into_view_if_needed()

    expect(page.locator("#html-test-reports")).to_contain_text("HTML Test Reports")
    expect(page.get_by_role("img", name="HTML Report")).to_be_visible()
