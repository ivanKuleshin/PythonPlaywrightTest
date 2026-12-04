import os

import pytest
from playwright.sync_api import Locator, Page


# pytest.mark.skip: the test is never run, and pytest reports it as skipped
@pytest.mark.skip(reason="Example: pytest.mark.skip never runs this test")
def test_footer_legal_links_label(logged_in_page: Page) -> None:
    """
    Test that the footer shows the legal links text (skipped example)
    """

    # CSS: div.footer_copy
    footer_label: Locator = logged_in_page.locator("//div[@class='footer_copy']")
    actual_text: str = footer_label.text_content() or ""

    assert "Terms of Service | Privacy Policy" in actual_text


# pytest.mark.skipif: the test is skipped only when the condition is True.
# Here it is skipped when the CI environment variable is NOT set (for example on a local machine).
@pytest.mark.skipif(
    os.getenv("CI") is None,
    reason="Example: pytest.mark.skipif skips this test when CI is not set",
)
def test_sort_dropdown_default_label(logged_in_page: Page) -> None:
    """
    Test that the product sort dropdown shows the real default option (skipif example)
    """

    # CSS: select.product_sort_container
    sort_dropdown: Locator = logged_in_page.locator("//select[@class='product_sort_container']")
    # the selected option is the one with the :checked pseudo-class
    selected_option: Locator = sort_dropdown.locator("option:checked")
    actual_text: str = selected_option.text_content() or ""

    assert actual_text == "Name (A to Z)"
