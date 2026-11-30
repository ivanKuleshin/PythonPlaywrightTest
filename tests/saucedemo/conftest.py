import pytest
from playwright.sync_api import Locator, Page, expect
from user_keys import UserKey


@pytest.fixture
def standard_user_credentials() -> dict[str, str]:
    # saucedemo.com accepts 'standard_user' with the shared password 'secret_sauce'
    return {"username": "standard_user", "password": "secret_sauce"}


@pytest.fixture
def visual_user_credentials() -> dict[str, str]:
    # saucedemo.com accepts 'visual_user' with the same shared password 'secret_sauce'
    return {"username": "visual_user", "password": "secret_sauce"}


@pytest.fixture
def saucedemo_users(
    standard_user_credentials: dict[str, str],
    visual_user_credentials: dict[str, str],
) -> dict[UserKey, dict[str, str]]:
    # map of user key -> login values, built from the single-user fixtures above
    return {
        UserKey.STANDARD_USER: standard_user_credentials,
        UserKey.VISUAL_USER: visual_user_credentials,
    }


@pytest.fixture
def logged_in_page(page: Page, standard_user_credentials: dict[str, str]) -> Page:
    # log in as standard_user so the test starts on the inventory page
    page.goto("https://www.saucedemo.com/")

    # Using Playwright's recommended built-in locators, not the project's XPath default
    username_input: Locator = page.get_by_role("textbox", name="Username")
    password_input: Locator = page.get_by_role("textbox", name="Password")
    login_button: Locator = page.get_by_role("button", name="Login")

    username_input.fill(standard_user_credentials["username"])
    password_input.fill(standard_user_credentials["password"])
    login_button.click()

    # after a successful login, saucedemo opens the inventory page
    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")

    return page
