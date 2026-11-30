import pytest
from playwright.sync_api import FrameLocator, Locator, Page, expect


@pytest.mark.smoke
def test_tooltip_text(page: Page) -> None:
    """
    Test that hovering the age field shows a tooltip with the expected text
    """

    page.goto("https://jqueryui.com/tooltip/")

    # The jQuery UI demo is rendered inside an iframe, so the locators start from the frame
    # CSS alternative: iframe.demo-frame
    demo_frame: FrameLocator = page.frame_locator("//iframe[@class='demo-frame']")

    # CSS alternative: #age
    age_field: Locator = demo_frame.locator("//input[@id='age']")
    age_field.hover()

    # CSS alternative: div[role='tooltip']
    tooltip: Locator = demo_frame.locator("//div[@role='tooltip']")
    expect(tooltip).to_be_visible()

    tooltip_text: str = tooltip.inner_text()
    assert tooltip_text == "We ask for your age only for statistical purposes."
