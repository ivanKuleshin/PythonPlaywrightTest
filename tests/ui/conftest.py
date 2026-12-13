"""Fixtures for the browser UI tests."""

from collections.abc import Iterator
from http.cookies import SimpleCookie
from urllib.parse import urljoin

import pytest
from playwright.sync_api import APIRequestContext, BrowserContext, Page, Playwright, Response

from api.constants.endpoints import Endpoints
from api.login_api import LoginApi
from api.logout_api import LogoutApi
from assertions.login_page_assertions import LoginPageAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from pages.login_page import LoginPage
from pages.rooms_page import RoomsPage

_TOKEN_COOKIE: str = "token"


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    """
    Open the login page and check that it is ready
    """

    login: LoginPage = LoginPage(page)
    login.open()
    LoginPageAssertions(login).is_ready()
    return login


@pytest.fixture(scope="session")
def auth_token(playwright: Playwright) -> Iterator[str]:
    """
    Sign in once per worker and revoke the token after the session
    """

    # dispose right away: the context would keep the login cookie
    request: APIRequestContext = playwright.request.new_context(base_url=settings.base_url)
    try:
        token: str = LoginApi(request).login(settings.admin_username, settings.admin_password).token
    finally:
        request.dispose()

    yield token

    logout_request: APIRequestContext = playwright.request.new_context(base_url=settings.base_url)
    try:
        LogoutApi(logout_request).logout(token)
    finally:
        logout_request.dispose()


@pytest.fixture
def revoke_own_login(context: BrowserContext, playwright: Playwright) -> Iterator[None]:
    """
    Revoke the tokens that a test got by signing in through the form

    Only tokens from this context's own login responses are revoked, so the shared `auth_token`
    stays valid even when it is also in the context as a cookie.
    """

    tokens: list[str] = []

    # the token is read from Set-Cookie: the browser drops the body once the page navigates
    def remember_token(response: Response) -> None:
        if response.url == urljoin(settings.base_url, Endpoints.LOGIN) and response.ok:
            cookie: SimpleCookie = SimpleCookie(response.header_value("set-cookie") or "")
            tokens.append(cookie[_TOKEN_COOKIE].value)

    context.on("response", remember_token)

    yield

    for token in tokens:
        # a fresh context sends no browser cookies, so only this token is revoked
        request: APIRequestContext = playwright.request.new_context(base_url=settings.base_url)
        try:
            LogoutApi(request).logout(token)
        finally:
            request.dispose()


@pytest.fixture
def rooms_page(login_page: LoginPage, page: Page, revoke_own_login: None) -> RoomsPage:
    """
    Sign in through the form with a login of the test's own and wait for the rooms page
    """

    login_page.login(settings.admin_username, settings.admin_password)
    rooms: RoomsPage = RoomsPage(page)
    RoomsPageAssertions(rooms).is_ready()
    return rooms
