import pytest
from playwright.sync_api import Browser, BrowserContext, Locator, Page, expect
from user_keys import UserKey

"""
BAD EXAMPLE, kept for comparison. Its test runs, and the good example below shows the fix.
Why it is bad:
- the two logins run one after another, so the two open contexts add no real coverage
- if the first login fails, the second user is never tried
- the failure report names only this test, not the user that failed
- cleanup needs a manual try/finally, and browser.new_context() skips the 10 s timeout
  that tests/conftest.py sets on the shared context fixture
- it uses the two fixtures below, which are defined in this file only for this example
"""


def test_bad_example_two_contexts(
    browser: Browser,
    standard_user_credentials: dict[str, str],
    visual_user_credentials: dict[str, str],
) -> None:
    """
    Test that the standard user and visual user can log in from separate browser contexts
    """

    context: BrowserContext = browser.new_context()
    context2: BrowserContext = browser.new_context()

    try:
        page: Page = context.new_page()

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

        # Log in as visual_user in the second, separate browser context
        page2: Page = context2.new_page()

        page2.goto("https://www.saucedemo.com/")

        visual_username_input: Locator = page2.get_by_role("textbox", name="Username")
        visual_password_input: Locator = page2.get_by_role("textbox", name="Password")
        visual_login_button: Locator = page2.get_by_role("button", name="Login")

        visual_username_input.fill(visual_user_credentials["username"])
        visual_password_input.fill(visual_user_credentials["password"])
        visual_login_button.click()

        expect(page2).to_have_url("https://www.saucedemo.com/inventory.html")
    finally:
        # Runs even when an assertion above fails, so both contexts always close
        context.close()
        context2.close()


# GOOD EXAMPLE: one test case per user, resolved from the saucedemo_users map.
@pytest.mark.regression
@pytest.mark.parametrize("user_key", [UserKey.STANDARD_USER, UserKey.VISUAL_USER])
def test_browser_context(
    page: Page,
    saucedemo_users: dict[UserKey, dict[str, str]],
    user_key: UserKey,
) -> None:
    """
    Test that each saucedemo user can log in and reach the inventory page
    """

    # resolve the parametrized key to its login values
    credentials: dict[str, str] = saucedemo_users[user_key]

    page.goto("https://www.saucedemo.com/")

    # Using Playwright's recommended built-in locators, not the project's XPath default
    username_input: Locator = page.get_by_role("textbox", name="Username")
    password_input: Locator = page.get_by_role("textbox", name="Password")
    login_button: Locator = page.get_by_role("button", name="Login")

    username_input.fill(credentials["username"])
    password_input.fill(credentials["password"])
    login_button.click()

    # after a successful login, saucedemo opens the inventory page
    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")
