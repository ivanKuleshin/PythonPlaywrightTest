"""Fixtures that open pages and sign in."""

from collections.abc import Callable, Iterator

import pytest
from playwright.sync_api import APIRequestContext, BrowserContext, Page, expect
from pytest_playwright.pytest_playwright import CreateContextCallback

from api.clients.auth.logout_client import LogoutClient
from api.models.requests.create_user_request import CreateUserRequest
from api.models.responses.user_response import UserResponse
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.admin_users_page_assertions import AdminUsersPageAssertions
from assertions.login_page_assertions import LoginPageAssertions
from assertions.receptionist_rooms_page_assertions import ReceptionistRoomsPageAssertions
from config import settings
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.admin_users_page import AdminUsersPage
from pages.private.bookings_page import BookingsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage
from pages.public.login_page import LoginPage

type OpenLoginPage = Callable[..., LoginPage]


@pytest.fixture
def login_page(open_login_page: OpenLoginPage) -> LoginPage:
    """
    Open the login page in the test's own tab and verify it is ready
    """

    return open_login_page(new_session=False)


@pytest.fixture
def open_login_page(
    page: Page, new_context: CreateContextCallback, api_request: APIRequestContext
) -> Iterator[OpenLoginPage]:
    """
    Open the login page and verify it is ready. After the test, sign out every session used.

    By default, each call opens a new browser session with its own cookies, for another user.
    `new_session=False` uses the test's own tab, the same one as `page`.
    """

    opened: list[BrowserContext] = []

    def _open(new_session: bool = True) -> LoginPage:
        main_page: Page = new_context().new_page() if new_session else page
        opened.append(main_page.context)

        session_page: LoginPage = LoginPage(main_page)
        session_page.open()
        LoginPageAssertions(session_page).is_ready()

        return session_page

    yield _open

    for context in opened:
        _sign_out(context, api_request)


@pytest.fixture
def admin_users_page(
    api_receptionist: UserResponse, open_login_page: OpenLoginPage
) -> AdminUsersPage:
    """
    Sign in as admin in a second browser session and open the users page.

    It is loaded once, so request it after the fixtures that change the receptionist.
    """

    session_page: LoginPage = open_login_page()
    session_page.login()
    AdminRoomsPageAssertions(AdminRoomsPage(session_page.page)).is_ready()
    admin_users_page: AdminUsersPage = AdminUsersPage(session_page.page)
    admin_users_page.open()
    users: AdminUsersPageAssertions = AdminUsersPageAssertions(admin_users_page)
    users.is_ready()
    users.has_user(api_receptionist.username)
    return admin_users_page


@pytest.fixture
def admin_rooms_page(login_page: LoginPage) -> AdminRoomsPage:
    """
    Sign in as admin through the form with a login of the test's own and wait for the rooms page
    """

    login_page.login()
    admin_rooms_page: AdminRoomsPage = AdminRoomsPage(login_page.page)
    AdminRoomsPageAssertions(admin_rooms_page).is_ready()
    return admin_rooms_page


@pytest.fixture
def receptionist_rooms_page(
    api_receptionist_credentials: CreateUserRequest, login_page: LoginPage
) -> ReceptionistRoomsPage:
    """
    Sign in as a new receptionist and wait for the rooms page
    """

    login_page.login(api_receptionist_credentials.username, api_receptionist_credentials.password)
    receptionist_rooms_page: ReceptionistRoomsPage = ReceptionistRoomsPage(login_page.page)
    ReceptionistRoomsPageAssertions(receptionist_rooms_page).is_ready()
    return receptionist_rooms_page


@pytest.fixture
def admin_bookings_page(admin_rooms_page: AdminRoomsPage) -> BookingsPage:
    """
    Open the bookings page as a signed-in admin.

    Request it after the fixtures that create rooms: the room list is loaded once.
    """

    admin_rooms_page.header.open_bookings()
    bookings_page: BookingsPage = BookingsPage(admin_rooms_page.page)
    expect(bookings_page.heading).to_be_visible()
    expect(bookings_page.add_button).to_be_enabled()
    return bookings_page


@pytest.fixture
def signed_in_admin_users_page(admin_rooms_page: AdminRoomsPage) -> AdminUsersPage:
    """
    Open the users page as the signed-in admin of the test
    """

    admin_rooms_page.header.open_users()
    users_page: AdminUsersPage = AdminUsersPage(admin_rooms_page.page)
    AdminUsersPageAssertions(users_page).is_ready()
    return users_page


def _sign_out(context: BrowserContext, api_request: APIRequestContext) -> None:
    # through the API, so the tab stays where the test left it for the failure screenshot
    for cookie in context.cookies(settings.base_url):
        if cookie["name"] == "token":
            LogoutClient(api_request).logout(cookie["value"])
