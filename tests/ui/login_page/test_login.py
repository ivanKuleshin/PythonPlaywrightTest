"""UI tests for the sign-in page."""

import json
from collections.abc import Callable
from urllib.parse import urljoin

import pytest
from playwright.sync_api import Cookie, Locator, Page, expect

from api.constants.known_issues import MACOS_WEBKIT_TAB_FOCUS, SILENT_FAILURE
from api.mocks.clients.auth_mock_client import AuthMockClient
from api.mocks.route_mock import RouteMock
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.common_assertions import assert_error_shown, assert_focused
from assertions.login_page_assertions import LoginPageAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from constants.user_constants import INVALID_CREDENTIALS_MESSAGE, WRONG_PASSWORD
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.rooms_page import RoomsPage
from pages.public.login_page import LoginPage

# swapcase changes every letter, so the variant differs whenever the value has a letter
_USERNAME_CASE_VARIANT: str = settings.admin_username.swapcase()
_PASSWORD_CASE_VARIANT: str = settings.admin_password.swapcase()


@pytest.mark.regression
@pytest.mark.parametrize(
    ("username", "password"),
    [
        pytest.param(settings.admin_username, WRONG_PASSWORD, id="valid-username-wrong-password"),
        pytest.param("no-such-user", settings.admin_password, id="unknown-username-valid-password"),
        pytest.param("", "", id="empty-username-and-password"),
        pytest.param("   ", "   ", id="spaces-only-username-and-password"),
        pytest.param(settings.admin_username, "", id="valid-username-empty-password"),
        pytest.param("", settings.admin_password, id="empty-username-valid-password"),
        pytest.param(
            _USERNAME_CASE_VARIANT,
            settings.admin_password,
            id="username-with-swapped-letter-case",
            marks=pytest.mark.skipif(
                settings.admin_username == _USERNAME_CASE_VARIANT,
                reason="the configured username has no letters",
            ),
        ),
        pytest.param(
            settings.admin_username,
            _PASSWORD_CASE_VARIANT,
            id="password-with-swapped-letter-case",
            marks=pytest.mark.skipif(
                settings.admin_password == _PASSWORD_CASE_VARIANT,
                reason="the configured password has no letters",
            ),
        ),
        pytest.param(
            f" {settings.admin_username} ",
            settings.admin_password,
            id="username-with-surrounding-spaces",
        ),
        pytest.param(
            settings.admin_username,
            f" {settings.admin_password} ",
            id="password-with-surrounding-spaces",
        ),
        pytest.param("a" * 5000, "b" * 5000, id="5000-character-username-and-password"),
        pytest.param(
            "!@#$%^&*()\"'<>", "!@#$%^&*()\"'<>", id="special-characters-in-username-and-password"
        ),
        pytest.param(settings.admin_username, "é", id="non-english-password"),
        pytest.param("админ😀", settings.admin_password, id="non-english-username"),
        pytest.param(
            settings.admin_username, f"{settings.admin_password}😀", id="emoji-in-password"
        ),
    ],
)
def test_login_with_invalid_credentials(
    login_page: LoginPage, username: str, password: str
) -> None:
    """
    Test that invalid credentials show an error and keep the user on the login page
    """

    # When
    login_page.login(username, password)

    # Then
    LoginPageAssertions(login_page).has_rejected_login(INVALID_CREDENTIALS_MESSAGE)


@pytest.mark.smoke
def test_login_with_valid_credentials(login_page: LoginPage) -> None:
    """
    Test that valid credentials open the rooms page
    """

    # Given
    login_page.username_input.fill(settings.admin_username)
    login_page.password_input.fill(settings.admin_password)

    # When
    login_page.sign_in_button.click()

    # Then
    # the header goes first: the URL check alone passes at once while the page is still /login
    RoomsPageAssertions(RoomsPage(login_page.page)).has_header()
    expect(login_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))


@pytest.mark.smoke
@pytest.mark.parametrize(
    "query",
    [
        pytest.param("", id="plain-address"),
        pytest.param("x=1", id="address-with-query"),
    ],
)
def test_signed_out_visitor_is_sent_to_login(page: Page, query: str) -> None:
    """
    Test that the rooms page redirects a signed-out visitor to the sign-in page
    """

    # Given
    rooms_page: RoomsPage = RoomsPage(page)

    # When
    rooms_page.open(query)

    # Then
    LoginPageAssertions(LoginPage(page)).is_shown_for_next(RoomsPage.PATH)
    expect(rooms_page.table).to_have_count(0)


@pytest.mark.smoke
@pytest.mark.parametrize(
    "query",
    [
        pytest.param("", id="plain-address"),
        pytest.param("x=1", id="address-with-query"),
    ],
)
def test_login_returns_to_the_requested_page(login_page: LoginPage, query: str) -> None:
    """
    Test that signing in after the redirect opens the rooms page
    """

    # Given
    RoomsPage(login_page.page).open(query)

    # When
    login_page.login(settings.admin_username, settings.admin_password)

    # Then
    expect(login_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    RoomsPageAssertions(RoomsPage(login_page.page)).has_header()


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
def test_login_ignores_external_next_address(login_page: LoginPage, next_path: str) -> None:
    """
    Test that an external `next` address is ignored and the rooms page opens after login
    """

    # Given
    login_page.open(next_path)

    # When
    login_page.login(settings.admin_username, settings.admin_password)

    # Then
    expect(login_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    RoomsPageAssertions(RoomsPage(login_page.page)).has_header()


@pytest.mark.smoke
def test_logout_opens_the_login_page(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that "Log out" opens the sign-in page
    """

    # When
    admin_rooms_page.header.logout()

    # Then
    expect(admin_rooms_page.page).to_have_url(urljoin(settings.base_url, LoginPage.PATH))
    LoginPageAssertions(LoginPage(admin_rooms_page.page)).has_usable_form()


@pytest.mark.smoke
def test_back_after_logout_shows_the_login_page(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that the browser's Back button after logout does not show the rooms page
    """

    # Given
    admin_rooms_page.header.logout()
    LoginPageAssertions(LoginPage(admin_rooms_page.page)).has_usable_form()

    # When
    admin_rooms_page.page.go_back()

    # Then
    LoginPageAssertions(LoginPage(admin_rooms_page.page)).is_shown_for_next(RoomsPage.PATH)
    expect(admin_rooms_page.table).to_have_count(0)


@pytest.mark.smoke
def test_rooms_page_redirects_after_logout(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that the rooms page redirects to sign in after logout
    """

    # Given
    admin_rooms_page.header.logout()
    LoginPageAssertions(LoginPage(admin_rooms_page.page)).has_usable_form()

    # When
    admin_rooms_page.open()

    # Then
    LoginPageAssertions(LoginPage(admin_rooms_page.page)).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.smoke
def test_failed_login_does_not_grant_access(login_page: LoginPage) -> None:
    """
    Test that after a failed login the rooms page still redirects to the sign-in page
    """

    # Given
    login_page.login(settings.admin_username, WRONG_PASSWORD)
    LoginPageAssertions(login_page).has_error(INVALID_CREDENTIALS_MESSAGE)

    # When
    RoomsPage(login_page.page).open()

    # Then
    LoginPageAssertions(login_page).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.regression
def test_login_works_after_failed_attempt(login_page: LoginPage) -> None:
    """
    Test that a correct login succeeds right after a failed one
    """

    # Given
    login_page.login(settings.admin_username, WRONG_PASSWORD)
    LoginPageAssertions(login_page).has_error(INVALID_CREDENTIALS_MESSAGE)

    # When
    login_page.login(settings.admin_username, settings.admin_password)

    # Then
    # the header goes first: the URL check alone passes at once while the page is still /login
    RoomsPageAssertions(RoomsPage(login_page.page)).has_header()
    expect(login_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))


@pytest.mark.regression
@pytest.mark.parametrize(
    ("start", "expected_next"),
    [
        pytest.param(
            lambda p: p.header.theme_toggle, lambda p: p.username_input, id="theme-to-username"
        ),
        pytest.param(
            lambda p: p.username_input, lambda p: p.password_input, id="username-to-password"
        ),
        pytest.param(
            lambda p: p.password_input,
            lambda p: p.sign_in_button,
            id="password-to-sign-in",
            marks=MACOS_WEBKIT_TAB_FOCUS,
        ),
    ],
)
def test_tab_moves_through_the_login_form_in_order(
    login_page: LoginPage,
    start: Callable[[LoginPage], Locator],
    expected_next: Callable[[LoginPage], Locator],
) -> None:
    """
    Test that Tab moves the focus from the theme button through the form fields to "Sign in"
    """

    # Given
    # the navigation links come before the theme button, so the walk starts there
    start(login_page).focus()

    # When
    login_page.page.keyboard.press("Tab")

    # Then
    assert_focused(expected_next(login_page))


@pytest.mark.regression
@pytest.mark.parametrize(
    ("submit_key", "focus_target"),
    [
        pytest.param("Enter", "username_input", id="enter-in-username"),
        pytest.param("Enter", "password_input", id="enter-in-password"),
        pytest.param("Enter", "sign_in_button", id="enter-on-button"),
        pytest.param("Space", "sign_in_button", id="space-on-button"),
    ],
)
def test_login_with_keyboard_only(
    login_page: LoginPage, submit_key: str, focus_target: str
) -> None:
    """
    Test that each keyboard way of submitting the filled form signs in
    """

    # Given
    login_page.username_input.fill(settings.admin_username)
    login_page.password_input.fill(settings.admin_password)
    target: Locator = getattr(login_page, focus_target)
    target.focus()

    # When
    login_page.page.keyboard.press(submit_key)

    # Then
    # the header goes first: the URL check alone passes at once while the page is still /login
    RoomsPageAssertions(RoomsPage(login_page.page)).has_header()
    expect(login_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))


@pytest.mark.regression
def test_password_stays_masked(login_page: LoginPage) -> None:
    """
    Test that the password field shows dots, also after a failed sign in
    """

    # Given
    _MASKED_TYPE: str = "password"

    # When
    login_page.login("no-such-user", "secret-value")

    # Then
    LoginPageAssertions(login_page).has_error(INVALID_CREDENTIALS_MESSAGE)
    expect(login_page.password_input).to_have_attribute("type", _MASKED_TYPE)


@pytest.mark.regression
def test_invalid_login_cookie_is_not_accepted(login_page: LoginPage) -> None:
    """
    Test that a made-up token cookie does not open the rooms page
    """

    # Given
    _GARBAGE_TOKEN: str = "garbage"
    # noinspection PyTypeChecker
    login_page.page.context.add_cookies(
        [{"name": "token", "value": _GARBAGE_TOKEN, "url": settings.base_url}]
    )

    # When
    RoomsPage(login_page.page).open()

    # Then
    LoginPageAssertions(login_page).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.regression
def test_login_survives_reload(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that the rooms page is still shown after a reload
    """

    # When
    admin_rooms_page.page.reload()

    # Then
    AdminRoomsPageAssertions(admin_rooms_page).has_admin_view()


@pytest.mark.regression
def test_login_is_shared_with_a_new_tab(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that a second tab of the same browser opens the rooms page without signing in
    """

    # Given
    new_admin_rooms_page: AdminRoomsPage = AdminRoomsPage(admin_rooms_page.page.context.new_page())

    # When
    new_admin_rooms_page.open()

    # Then
    expect(new_admin_rooms_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    AdminRoomsPageAssertions(new_admin_rooms_page).has_admin_view()


@pytest.mark.regression
def test_logout_removes_the_token_cookie(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that "Log out" removes the token cookie from the browser
    """

    # When
    admin_rooms_page.header.logout()

    # Then
    LoginPageAssertions(LoginPage(admin_rooms_page.page)).has_usable_form()
    # Playwright has no web-first assertion for cookies, so this plain check comes after the page
    # check above, which waits until the server has answered the logout
    cookies: list[Cookie] = admin_rooms_page.page.context.cookies(settings.base_url)
    assert [cookie for cookie in cookies if cookie["name"] == "token"] == []


@pytest.mark.regression
def test_old_login_cookie_is_rejected_after_logout(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that the token of a logged-out session is no longer accepted
    """

    # Given
    old_cookies: list[Cookie] = [
        cookie
        for cookie in admin_rooms_page.page.context.cookies(settings.base_url)
        if cookie["name"] == "token"
    ]
    admin_rooms_page.header.logout()
    LoginPageAssertions(LoginPage(admin_rooms_page.page)).has_usable_form()
    # noinspection PyTypeChecker
    admin_rooms_page.page.context.add_cookies(old_cookies)

    # When
    admin_rooms_page.open()

    # Then
    LoginPageAssertions(LoginPage(admin_rooms_page.page)).is_shown_for_next(RoomsPage.PATH)
    # without this check the test would also pass if the old cookie was never put back;
    # add_cookies() is synchronous and cookies have no web-first assertion, so a plain check
    restored: list[Cookie] = admin_rooms_page.page.context.cookies(settings.base_url)
    assert [c["value"] for c in restored] == [c["value"] for c in old_cookies]


@pytest.mark.regression
def test_login_page_redirects_signed_in_user_to_rooms(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that a signed-in user who opens the sign-in page lands on the rooms page
    """

    # When
    login_page: LoginPage = LoginPage(admin_rooms_page.page)
    login_page.open()

    # Then
    # the header goes first: the URL check alone passes at once while the page is still /login
    RoomsPageAssertions(RoomsPage(admin_rooms_page.page)).has_header()
    expect(login_page.username_input).to_have_count(0)
    expect(admin_rooms_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))


@pytest.mark.regression
def test_login_cookie_attributes(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that the token cookie is HttpOnly, SameSite=Strict, for "/" and ends with the session
    """

    # Given
    # Playwright reports a session cookie (no expiry date) as -1
    _SESSION_EXPIRES: int = -1

    # When
    cookies: list[Cookie] = admin_rooms_page.page.context.cookies(admin_rooms_page.page.url)

    # Then
    # cookies have no web-first assertion; the signed-in page already shows the cookie is set
    attributes: list[tuple[bool, str, str, float]] = [
        (c["httpOnly"], c["sameSite"], c["path"], c["expires"])
        for c in cookies
        if c["name"] == "token"
    ]
    assert attributes == [(True, "Strict", "/", _SESSION_EXPIRES)]


@pytest.mark.regression
def test_login_cookie_is_hidden_from_page_scripts(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that document.cookie does not list the token cookie
    """

    # Given
    cookie_names: list[str] = [
        c["name"] for c in admin_rooms_page.page.context.cookies(settings.base_url)
    ]
    assert "token" in cookie_names

    # When
    script_cookies: str = admin_rooms_page.get_script_cookies()

    # Then
    assert "token" not in script_cookies


@pytest.mark.regression
def test_web_storage_holds_no_token_or_password(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that local and session storage hold neither the token nor the password
    """

    # Given
    tokens: list[str] = [
        c["value"]
        for c in admin_rooms_page.page.context.cookies(settings.base_url)
        if c["name"] == "token"
    ]
    assert len(tokens) == 1

    # When
    storage: str = admin_rooms_page.get_web_storage()

    # Then
    assert tokens[0] not in storage
    # JSON escapes quotes and backslashes, so search for the password as JSON writes it
    assert json.dumps(settings.admin_password, ensure_ascii=False)[1:-1] not in storage


@pytest.mark.regression
@SILENT_FAILURE
def test_blocked_sign_in_shows_an_error(login_page: LoginPage, auth_mock: AuthMockClient) -> None:
    """
    Test that a sign-in request that cannot reach the server is reported to the user
    """

    # Given
    sign_in: RouteMock = auth_mock.block_login()

    # When
    with sign_in.expect_failure():
        login_page.login()

    # Then
    expect(login_page.page).to_have_url(urljoin(settings.base_url, LoginPage.PATH))
    expect(login_page.username_input).to_have_value(settings.admin_username)

    assert_error_shown(login_page.error)
