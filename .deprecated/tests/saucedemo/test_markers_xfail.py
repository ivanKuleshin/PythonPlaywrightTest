import pytest
from playwright.sync_api import Locator, Page


# Each test below has a deliberately wrong expected value. xfail marks it as a known failure,
# so the suite stays green. To make a test pass, change its expected value to the real label
# and remove its xfail marker.
@pytest.mark.smoke
@pytest.mark.xfail(reason="Intentional: expected title is wrong. Real page title is 'Products'")
def test_inventory_title_label(logged_in_page: Page) -> None:
    """
    Test that the inventory page heading shows the expected title label
    """

    # CSS: span.title
    title_label: Locator = logged_in_page.locator("//span[@class='title']")
    actual_text: str = title_label.text_content() or ""

    assert actual_text == "Product List"


@pytest.mark.regression
@pytest.mark.xfail(reason="Intentional: expected cart label is wrong. Real label is 'Cart, empty'")
def test_cart_link_label(logged_in_page: Page) -> None:
    """
    Test that the cart link has the expected accessible label when the cart is empty
    """

    # CSS: a.shopping_cart_link
    cart_link: Locator = logged_in_page.locator("//a[@class='shopping_cart_link']")
    actual_label: str = cart_link.get_attribute("aria-label") or ""

    assert actual_label == "Cart, 0 items"
