"""Fixtures that open pages and sign in."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import BrowserContext, Page, expect

from api.models.requests.create_user_request import CreateUserRequest
from api.models.responses.user_response import UserResponse
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.admin_users_page_assertions import AdminUsersPageAssertions
from assertions.login_page_assertions import LoginPageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from assertions.receptionist_rooms_page_assertions import ReceptionistRoomsPageAssertions
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.admin_users_page import AdminUsersPage
from pages.private.bookings_page import BookingsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage
from pages.public.home_page import HomePage
from pages.public.login_page import LoginPage


@pytest.fixture
def login_page(page: Page) -> Iterator[LoginPage]:
    """
    Open the login page and verify it is ready.
    After the test, log out if the browser is still signed in.
    """

    yield from _open_login_page(page)


@pytest.fixture
def second_login_page(second_context: BrowserContext) -> Iterator[LoginPage]:
    """
    Like `login_page`, but in a second browser session
    """

    yield from _open_login_page(second_context.new_page())


def _open_login_page(page: Page) -> Iterator[LoginPage]:
    login_page: LoginPage = LoginPage(page)
    login_page.open()
    LoginPageAssertions(login_page).is_ready()

    yield login_page

    _sign_out(page)


def _sign_out(page: Page) -> None:
    # wait for the signed-out header, so the logout reaches the server before the browser closes
    home_page: HomePage = HomePage(page)
    if home_page.logout_if_signed_in():
        PublicPageAssertions(home_page).has_signed_out_header()


@pytest.fixture
def admin_users_page(
    api_receptionist: UserResponse, second_login_page: LoginPage
) -> AdminUsersPage:
    """
    Sign in as admin in a second browser session and open the users page.

    It is loaded once, so request it after the fixtures that change the receptionist.
    """

    second_login_page.login()
    AdminRoomsPageAssertions(AdminRoomsPage(second_login_page.page)).is_ready()
    admin_users_page: AdminUsersPage = AdminUsersPage(second_login_page.page)
    admin_users_page.open()
    users: AdminUsersPageAssertions = AdminUsersPageAssertions(admin_users_page)
    users.is_ready()
    users.has_user(api_receptionist.username)
    return admin_users_page


@pytest.fixture
def admin_rooms_page(login_page: LoginPage, page: Page) -> AdminRoomsPage:
    """
    Sign in as admin through the form with a login of the test's own and wait for the rooms page
    """

    login_page.login()
    admin_rooms_page: AdminRoomsPage = AdminRoomsPage(page)
    AdminRoomsPageAssertions(admin_rooms_page).is_ready()
    return admin_rooms_page


@pytest.fixture
def receptionist_rooms_page(
    api_receptionist_credentials: CreateUserRequest, login_page: LoginPage, page: Page
) -> ReceptionistRoomsPage:
    """
    Sign in as a new receptionist and wait for the rooms page
    """

    login_page.login(api_receptionist_credentials.username, api_receptionist_credentials.password)
    receptionist_rooms_page: ReceptionistRoomsPage = ReceptionistRoomsPage(page)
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
