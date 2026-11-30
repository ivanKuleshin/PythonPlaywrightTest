from pathlib import Path

import pytest
from playwright.sync_api import Browser, Page, StorageState, expect

from pages.login_page import LoginPage

_MAIN_URL: str = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"
_DASHBOARD_URL: str = "https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index"

_LOGGED_BROWSER_STATE_PATH: Path = (
    Path(__file__).resolve().parents[2] / "resources" / "browserstates" / "login_state.json"
)


def test_login(page: Page) -> None:
    """
    Test that a user can log in and save the logged-in browser state to a file
    """

    page.goto(_MAIN_URL)
    expect(page).to_have_title("OrangeHRM")

    page.get_by_placeholder("Username").fill("Admin")
    page.get_by_placeholder("Password").fill("admin123")
    page.get_by_role("button", name="Login").click()

    # CSS alternative: expect(page.locator("img.oxd-userdropdown-img")).to_be_visible()
    expect(page.locator("//img[@class='oxd-userdropdown-img']")).to_be_visible()

    # Writes a shared file: parallel workers can overwrite it or read a stale one.
    # test_reuse_login_fixture shows a safer way.
    _LOGGED_BROWSER_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    page.context.storage_state(path=_LOGGED_BROWSER_STATE_PATH)


def test_login_page_object(login_page: LoginPage, page: Page) -> None:
    """
    Test that a user can log in using the Login page object
    """

    login_page.login("Admin", "admin123")

    expect(page.locator("//img[@class='oxd-userdropdown-img']")).to_be_visible()


def test_reuse_login(browser: Browser) -> None:
    """
    Test that a saved login state lets the dashboard load without logging in again
    """

    # Depends on test_login running first, so it fails when run alone, reordered, or in parallel.
    # test_reuse_login_fixture avoids this by creating its own login state.
    # Throw an error if login_state.json does not exist
    if not _LOGGED_BROWSER_STATE_PATH.exists():
        raise FileNotFoundError(
            f"{_LOGGED_BROWSER_STATE_PATH} does not exist. Please run test_login first."
        )

    # Reuse saved cookies and localStorage to skip logging in again
    context = browser.new_context(storage_state=_LOGGED_BROWSER_STATE_PATH)
    page = context.new_page()

    page.goto(_DASHBOARD_URL)
    expect(page.locator("//h6[text()='Dashboard']")).to_be_visible()


@pytest.fixture(scope="session")
def login_state(browser: Browser) -> StorageState:
    """
    Log in once per test session and return the storage state in memory.

    pytest caches the result for the session, so every test that uses it shares one login.
    Each pytest-xdist worker is its own session, so each worker logs in once.
    Only tests in this module can see it; move it to conftest.py to share it with others.
    """

    context = browser.new_context()
    page = context.new_page()
    page.goto(_MAIN_URL)
    page.get_by_placeholder("Username").fill("Admin")
    page.get_by_placeholder("Password").fill("admin123")
    page.get_by_role("button", name="Login").click()
    expect(page.locator("//img[@class='oxd-userdropdown-img']")).to_be_visible()

    # Return the state as a dict instead of a file, so parallel workers never share one
    state: StorageState = context.storage_state()
    context.close()
    return state


def test_reuse_login_state_fixture(browser: Browser, login_state: StorageState) -> None:
    """
    Test that an in-memory login state lets the dashboard load without logging in again
    """

    # Runs alone, in any order, and in parallel: each worker logs in once and keeps its own state
    context = browser.new_context(storage_state=login_state)
    page = context.new_page()

    page.goto(_DASHBOARD_URL)
    expect(page.locator("//h6[text()='Dashboard']")).to_be_visible()
    context.close()


@pytest.mark.regression
def test_forgot_password(page: Page) -> None:
    """
    Test that the forgot password link opens the reset page and goes back to the login page
    """

    page.goto(_MAIN_URL)
    expect(page).to_have_title("OrangeHRM")

    page.locator("//div[@class='orangehrm-login-forgot']/p").click()
    expect(page).to_have_url(
        "https://opensource-demo.orangehrmlive.com/web/index.php/auth/requestPasswordResetCode"
    )
    expect(
        page.locator("//div[@class='orangehrm-card-container']//h6").filter(
            has_text="Reset Password"
        )
    ).to_be_visible()

    # go back to login page
    page.go_back()

    expect(page.locator("//img[@alt='company-branding']")).to_be_visible()
