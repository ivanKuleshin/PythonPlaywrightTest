"""UI tests for the sign-in page."""

from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, expect

from assertions.login_page_assertions import LoginPageAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from pages.login_page import LoginPage
from pages.rooms_page import RoomsPage


@pytest.mark.regression
@pytest.mark.parametrize(
    ("username", "password"),
    [
        pytest.param(settings.admin_username, "wrong-password", id="wrong-password"),
        pytest.param("no-such-user", settings.admin_password, id="unknown-user"),
        pytest.param("", "", id="empty-fields"),
        pytest.param("   ", "   ", id="blank-fields"),
        pytest.param(settings.admin_username, "", id="no-password"),
        pytest.param("", settings.admin_password, id="no-username"),
        pytest.param(settings.admin_username.upper(), settings.admin_password, id="username-case"),
        pytest.param(settings.admin_username, settings.admin_password.upper(), id="password-case"),
        pytest.param(f" {settings.admin_username} ", settings.admin_password, id="padded-username"),
        pytest.param(settings.admin_username, f" {settings.admin_password} ", id="padded-password"),
        pytest.param("a" * 5000, "b" * 5000, id="very-long-values"),
        pytest.param("' OR '1'='1", "<b>x</b>", id="injection-like-text"),
    ],
)
def test_login_with_invalid_credentials(
    login_page: LoginPage, page: Page, username: str, password: str
) -> None:
    """
    Test that invalid credentials show an error and keep the user on the login page
    """

    # Given
    _INVALID_CREDENTIALS_MESSAGE: str = "invalid username or password"

    # When
    login_page.login(username, password)

    # Then
    expect(login_page.error).to_have_text(_INVALID_CREDENTIALS_MESSAGE)
    expect(page).to_have_url(urljoin(settings.base_url, LoginPage.PATH))


@pytest.mark.smoke
def test_login_with_valid_credentials(
    login_page: LoginPage, page: Page, revoke_own_login: None
) -> None:
    """
    Test that valid credentials open the rooms page with a masked password
    """

    # When
    login_page.username_input.fill(settings.admin_username)
    login_page.password_input.fill(settings.admin_password)

    # Then
    expect(login_page.password_input).to_have_attribute("type", "password")

    # When
    login_page.sign_in_button.click()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    RoomsPageAssertions(RoomsPage(page)).has_header()


@pytest.mark.smoke
@pytest.mark.parametrize(
    "query",
    [
        pytest.param("", id="plain-address"),
        pytest.param("x=1", id="address-with-query"),
    ],
)
def test_signed_out_visitor_is_sent_to_login_and_back(
    page: Page, revoke_own_login: None, query: str
) -> None:
    """
    Test that a signed-out visitor is sent to sign in and then back to the rooms page
    """

    # Given
    rooms: RoomsPage = RoomsPage(page)
    login: LoginPage = LoginPage(page)

    # When
    rooms.open(query)

    # Then
    LoginPageAssertions(login).is_shown_for_next(RoomsPage.PATH)
    expect(rooms.table).to_have_count(0)

    # When
    login.login(settings.admin_username, settings.admin_password)

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    RoomsPageAssertions(rooms).has_header()


@pytest.mark.regression
@pytest.mark.parametrize(
    "next_path",
    [
        pytest.param("https://example.invalid/", id="absolute-url"),
        pytest.param("javascript:alert(1)", id="javascript-url"),
        pytest.param("example.invalid", id="bare-host"),
        pytest.param("", id="empty"),
    ],
)
def test_login_ignores_external_next_address(
    login_page: LoginPage, page: Page, revoke_own_login: None, next_path: str
) -> None:
    """
    Test that an external `next` address is ignored and the rooms page opens after login
    """

    # Given
    login_page.open(next_path)

    # When
    login_page.login(settings.admin_username, settings.admin_password)

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    RoomsPageAssertions(RoomsPage(page)).has_header()


@pytest.mark.smoke
def test_logout_ends_the_access(signed_in_rooms_page: RoomsPage, page: Page) -> None:
    """
    Test that logging out opens the sign-in page and the rooms page is no longer reachable
    """

    # When
    signed_in_rooms_page.logout()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, LoginPage.PATH))
    login: LoginPageAssertions = LoginPageAssertions(LoginPage(page))
    login.is_ready()

    # When
    page.go_back()

    # Then
    login.is_shown_for_next(RoomsPage.PATH)
    expect(signed_in_rooms_page.table).to_have_count(0)

    # When
    signed_in_rooms_page.open()

    # Then
    login.is_shown_for_next(RoomsPage.PATH)


@pytest.mark.smoke
def test_failed_login_does_not_grant_access(login_page: LoginPage, page: Page) -> None:
    """
    Test that after a failed login the rooms page still redirects to the sign-in page
    """

    # Given
    login_page.login(settings.admin_username, "wrong-password")
    expect(login_page.error).to_be_visible()

    # When
    RoomsPage(page).open()

    # Then
    LoginPageAssertions(login_page).is_shown_for_next(RoomsPage.PATH)
