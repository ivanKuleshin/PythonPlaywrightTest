from collections.abc import Generator

import pytest
from playwright.sync_api import Locator, Page, expect


@pytest.fixture
def logged_in_page(page: Page) -> Generator[Page]:
    _MAIN_URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"
    page.goto(_MAIN_URL)
    expect(page).to_have_title("OrangeHRM")

    page.get_by_placeholder("Username").fill("Admin")
    page.get_by_placeholder("Password").fill("admin123")
    page.get_by_role("button", name="Login").click()

    page.wait_for_url("**/dashboard/index")

    yield page

    ## Cleanup: log out after the test
    page.locator("//span[@class='oxd-userdropdown-tab']").click()
    # The dropdown items are menu-items, not links
    logout_button: Locator = page.get_by_role("menuitem", name="Logout")
    expect(logout_button).to_be_visible()
    logout_button.click()

    page.wait_for_url("**/login")
