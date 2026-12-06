"""UI tests for the sign-in page."""

import pytest
from playwright.sync_api import Page, expect

from config import settings
from pages.login_page import LoginPage

INVALID_CREDENTIALS_MESSAGE: str = "invalid username or password"


@pytest.mark.regression
@pytest.mark.parametrize(
    ("username", "password"),
    [
        pytest.param(settings.admin_username, "wrong-password", id="wrong-password"),
        pytest.param("no-such-user", settings.admin_password, id="unknown-user"),
        pytest.param("", "", id="empty-fields"),
    ],
)
def test_login_with_invalid_credentials(
    login_page: LoginPage, page: Page, username: str, password: str
) -> None:
    """
    Test that invalid credentials show an error and keep the user on the login page
    """

    login_page.login(username, password)

    expect(login_page.error).to_have_text(INVALID_CREDENTIALS_MESSAGE)
    expect(page).to_have_url(f"{settings.base_url}{LoginPage.PATH}")
