import pytest
from playwright.sync_api import Locator, Page, expect

_MAIN_URL = "https://practice-automation.com/spinners/"


@pytest.mark.regression
def test_throttled_spinner_page(throttled_spinner_page: Page) -> None:
    """
    Test that the spinner shows, hides, and the first paragraph appears on a slow 3G connection
    """

    # Return once the response starts, so the spinner can be seen while the page loads
    throttled_spinner_page.goto(_MAIN_URL, wait_until="commit")

    # CSS: div.spinner
    spinner: Locator = throttled_spinner_page.locator("//div[@class='spinner']")
    # CSS: div.spinner.spinner-hidden
    hidden_spinner: Locator = throttled_spinner_page.locator(
        "//div[@class='spinner spinner-hidden']"
    )
    # The spinner appears a few seconds after the response starts on 3G
    expect(spinner).to_be_visible()
    # The page script adds spinner-hidden when loading ends; the spinner must exist and be hidden
    # to_be_attached() waits until the element exists in the DOM; hidden elements still count
    expect(hidden_spinner).to_be_attached()
    expect(hidden_spinner).to_be_hidden()

    # CSS: .entry-content > p:first-child
    first_paragraph: Locator = throttled_spinner_page.locator("//div[@class='entry-content']/p[1]")
    expect(first_paragraph).to_be_visible()
    expect(first_paragraph).to_have_text("This page shows a spinner on page load.")


def test_delayed_spinner_page_webkit(webkit_spinner_page: Page) -> None:
    """
    Test that the spinner shows, hides, and the first paragraph appears in WebKit with delays
    """

    # Return once the response starts, so the spinner can be seen while the page loads
    webkit_spinner_page.goto(_MAIN_URL, wait_until="commit")

    # CSS: div.spinner
    spinner: Locator = webkit_spinner_page.locator("//div[@class='spinner']")
    # CSS: div.spinner.spinner-hidden
    hidden_spinner: Locator = webkit_spinner_page.locator("//div[@class='spinner spinner-hidden']")
    expect(spinner).to_be_visible()
    # The page script adds spinner-hidden when loading ends; the spinner must exist and be hidden
    # to_be_attached() waits until the element exists in the DOM; hidden elements still count
    expect(hidden_spinner).to_be_attached()
    expect(hidden_spinner).to_be_hidden()

    # CSS: .entry-content > p:first-child
    first_paragraph: Locator = webkit_spinner_page.locator("//div[@class='entry-content']/p[1]")
    expect(first_paragraph).to_be_visible()
    expect(first_paragraph).to_have_text("This page shows a spinner on page load.")
