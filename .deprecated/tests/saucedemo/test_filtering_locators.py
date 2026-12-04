import pytest
from playwright.sync_api import Locator, Page, expect


@pytest.mark.smoke
def test_filtering_locators(page: Page) -> None:
    page.goto("https://www.saucedemo.com/")

    page.get_by_placeholder("Username").fill("standard_user")
    page.get_by_placeholder("Password").fill("secret_sauce")
    page.locator("//input[@id='login-button']").click()

    expect(page.locator("//div[@class='app_logo']")).to_be_visible()

    # filtering by text
    product: Locator = page.locator(
        "//div[@class='inventory_list']/div[@class='inventory_item']"
    ).filter(has_text="Sauce Labs Onesie")
    product.get_by_text("Add to cart").click()

    expect(
        page.locator("//a[@class='shopping_cart_link' and @aria-label='Cart, 1 items']")
    ).to_be_visible()
