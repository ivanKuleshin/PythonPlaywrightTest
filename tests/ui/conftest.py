"""Fixtures for the browser UI tests."""

import pytest
import requests
from playwright.sync_api import BrowserContext, Page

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
def auth_token() -> str:
    """
    Sign in through the API once per worker and return the token
    """

    response: requests.Response = requests.post(
        f"{settings.base_url}/api/auth/login",
        json={"username": settings.admin_username, "password": settings.admin_password},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()["token"]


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
