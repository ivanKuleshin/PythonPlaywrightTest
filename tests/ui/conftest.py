"""Fixtures for the browser UI tests."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, Page, Playwright

from api.login_api import LoginApi
from api.logout_api import LogoutApi
from assertions.login_page_assertions import LoginPageAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from pages.login_page import LoginPage
from pages.public_page import HOME_PATH, PublicPage
from pages.rooms_page import RoomsPage


@pytest.fixture
def login_page(page: Page) -> Iterator[LoginPage]:
    """
    Open the login page and check that it is ready

    After the test, sign out through the "Log out" button of a public page when the browser is
    still signed in, so the app keeps no unused logins. A test that logged out, or never signed
    in, finds no button and nothing happens.
    """

    login: LoginPage = LoginPage(page)
    login.open()
    LoginPageAssertions(login).is_ready()

    yield login

    PublicPage(page, HOME_PATH).logout_if_signed_in()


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
def rooms_page(login_page: LoginPage, page: Page) -> RoomsPage:
    """
    Sign in through the form with a login of the test's own and wait for the rooms page
    """

    login_page.login(settings.admin_username, settings.admin_password)
    rooms: RoomsPage = RoomsPage(page)
    RoomsPageAssertions(rooms).is_ready()
    return rooms
