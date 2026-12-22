"""API context and token shared by the setup and cleanup fixtures."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, Playwright

from api.clients.auth.login_client import LoginClient
from api.clients.auth.logout_client import LogoutClient
from config import settings


@pytest.fixture(scope="session")
def auth_token(playwright: Playwright) -> Iterator[str]:
    """
    Sign in once per worker and revoke the token after the session
    """

    # dispose right away: the context would keep the login cookie
    request: APIRequestContext = playwright.request.new_context(base_url=settings.base_url)
    try:
        token: str = (
            LoginClient(request).login(settings.admin_username, settings.admin_password).token
        )
    finally:
        request.dispose()

    yield token

    logout_request: APIRequestContext = playwright.request.new_context(base_url=settings.base_url)
    try:
        LogoutClient(logout_request).logout(token)
    finally:
        logout_request.dispose()


@pytest.fixture(scope="session")
def api_request(playwright: Playwright) -> Iterator[APIRequestContext]:
    """
    One API context per worker for setup and cleanup calls; it sends tokens only as headers
    """

    request: APIRequestContext = playwright.request.new_context(base_url=settings.base_url)
    yield request
    request.dispose()
