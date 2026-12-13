"""Fixtures for the browser UI tests."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, BrowserContext, Cookie, Page, Playwright

from api.login_api import LoginApi
from api.logout_api import LogoutApi
from assertions.login_page_assertions import LoginPageAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from pages.login_page import LoginPage
from pages.rooms_page import RoomsPage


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
def rooms_page(page: Page, context: BrowserContext, auth_token: str) -> RoomsPage:
    """
    Open the rooms page as a signed-in admin
    """

    # the cookie belongs to one exact host, so it uses the same base URL the tests browse
    # noinspection PyTypeChecker
    context.add_cookies([{"name": "token", "value": auth_token, "url": settings.base_url}])
    rooms: RoomsPage = RoomsPage(page)
    rooms.open()
    RoomsPageAssertions(rooms).is_ready()
    return rooms


@pytest.fixture
def revoke_own_login(context: BrowserContext, playwright: Playwright) -> Iterator[None]:
    """
    Revoke the token that a test got by signing in through the form

    Only the shared `auth_token` is spared: this one belongs to the test's own login.
    """

    yield

    cookies: list[Cookie] = context.cookies(settings.base_url)
    tokens: list[str] = [cookie["value"] for cookie in cookies if cookie["name"] == "token"]
    for token in tokens:
        request: APIRequestContext = playwright.request.new_context(base_url=settings.base_url)
        try:
            LogoutApi(request).logout(token)
        finally:
            request.dispose()


@pytest.fixture
def signed_in_rooms_page(login_page: LoginPage, page: Page, revoke_own_login: None) -> RoomsPage:
    """
    Sign in through the form with a login of the test's own and wait for the rooms page
    """

    login_page.login(settings.admin_username, settings.admin_password)
    rooms: RoomsPage = RoomsPage(page)
    RoomsPageAssertions(rooms).is_ready()
    return rooms
