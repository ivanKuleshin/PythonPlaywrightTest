"""Fixtures for the browser UI tests."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, Page, Playwright

from api.login_api import LoginApi
from api.logout_api import LogoutApi
from assertions.login_page_assertions import LoginPageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from pages.private.rooms_page import RoomsPage
from pages.public.home_page import HomePage
from pages.public.login_page import LoginPage


@pytest.fixture
def login_page(page: Page) -> Iterator[LoginPage]:
    """
    Open the login page and verify it is ready.
    After the test, log out if the browser is still signed in.
    """

    login_page: LoginPage = LoginPage(page)
    login_page.open()
    LoginPageAssertions(login_page).is_ready()

    yield login_page

    # wait for the signed-out header, so the logout reaches the server before the browser closes
    home_page: HomePage = HomePage(page)
    if home_page.logout_if_signed_in():
        PublicPageAssertions(home_page).has_signed_out_header()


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

    login_page.login()
    rooms_page: RoomsPage = RoomsPage(page)
    RoomsPageAssertions(rooms_page).is_ready()
    return rooms_page
