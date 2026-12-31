"""Fixtures that open pages and sign in."""

from collections.abc import Callable

import pytest
from playwright.sync_api import APIRequestContext, BrowserContext, Page, expect
from pytest_playwright.pytest_playwright import CreateContextCallback

from api.clients.auth_client import AuthClient
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.admin_users_page_assertions import AdminUsersPageAssertions
from assertions.home_page_assertions import HomePageAssertions
from assertions.login_page_assertions import LoginPageAssertions
from assertions.receptionist_rooms_page_assertions import ReceptionistRoomsPageAssertions
from config import settings
from models.user_model import UserModel
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.admin_users_page import AdminUsersPage
from pages.private.bookings_page import BookingsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage
from pages.public.about_page import AboutPage
from pages.public.contact_page import ContactPage
from pages.public.home_page import HomePage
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
    request: pytest.FixtureRequest,
    page: Page,
    new_context: CreateContextCallback,
    api_request: APIRequestContext,
) -> OpenLoginPage:
    """
    Open the login page and verify it is ready. After the test, sign out every session used.

    By default, each call opens a new browser session with its own cookies, for another user.
    `new_session=False` uses the test's own tab, the same one as `page`.
    """

    def _open(new_session: bool = True) -> LoginPage:
        main_page: Page = new_context().new_page() if new_session else page
        # one finalizer per session: if one sign-out fails, the others still run
        request.addfinalizer(lambda: _sign_out_via_api(main_page.context, api_request))

        session_page: LoginPage = LoginPage(main_page)
        session_page.open()
        LoginPageAssertions(session_page).is_ready()

        return session_page

    return _open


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
    api_receptionist: UserModel, login_page: LoginPage
) -> ReceptionistRoomsPage:
    """
    Sign in as a new receptionist and wait for the rooms page
    """

    login_page.login(api_receptionist.username, api_receptionist.password)
    receptionist_rooms_page: ReceptionistRoomsPage = ReceptionistRoomsPage(login_page.page)
    ReceptionistRoomsPageAssertions(receptionist_rooms_page).is_ready()
    return receptionist_rooms_page


# --- Signed in through the API: for tests where signing in is only a precondition ---


@pytest.fixture
def api_admin_rooms_page(
    request: pytest.FixtureRequest, page: Page, api_request: APIRequestContext
) -> AdminRoomsPage:
    """
    Sign in as admin through the API and open the rooms page
    """

    _sign_in_via_api(request, page, api_request, settings.admin_username, settings.admin_password)
    rooms_page: AdminRoomsPage = AdminRoomsPage(page)
    rooms_page.open()
    AdminRoomsPageAssertions(rooms_page).is_ready()
    return rooms_page


@pytest.fixture
def api_receptionist_rooms_page(
    api_receptionist: UserModel,
    request: pytest.FixtureRequest,
    page: Page,
    api_request: APIRequestContext,
) -> ReceptionistRoomsPage:
    """
    Sign in as a new receptionist through the API and open the rooms page
    """

    _sign_in_via_api(
        request, page, api_request, api_receptionist.username, api_receptionist.password
    )
    rooms_page: ReceptionistRoomsPage = ReceptionistRoomsPage(page)
    rooms_page.open()
    ReceptionistRoomsPageAssertions(rooms_page).is_ready()
    return rooms_page


@pytest.fixture
def api_admin_bookings_page(api_admin_rooms_page: AdminRoomsPage) -> BookingsPage:
    """
    Open the bookings page as an admin signed in through the API.

    Request it after the fixtures that create rooms: the room list is loaded once.
    """

    api_admin_rooms_page.header.open_bookings()
    bookings_page: BookingsPage = BookingsPage(api_admin_rooms_page.page)
    expect(bookings_page.heading).to_be_visible()
    expect(bookings_page.add_button).to_be_enabled()
    return bookings_page


@pytest.fixture
def api_admin_users_page(api_admin_rooms_page: AdminRoomsPage) -> AdminUsersPage:
    """
    Open the users page as an admin signed in through the API
    """

    api_admin_rooms_page.header.open_users()
    users_page: AdminUsersPage = AdminUsersPage(api_admin_rooms_page.page)
    AdminUsersPageAssertions(users_page).is_ready()
    return users_page


# --- Public pages ---


@pytest.fixture
def home_page(page: Page) -> HomePage:
    """
    Open the home page and verify it is ready
    """

    home_page: HomePage = HomePage(page)
    home_page.open()
    HomePageAssertions(home_page).is_ready()
    return home_page


@pytest.fixture
def about_page(page: Page) -> AboutPage:
    """
    Open the about page
    """

    about_page: AboutPage = AboutPage(page)
    about_page.open()
    expect(about_page.heading).to_be_visible()
    return about_page


@pytest.fixture
def contact_page(page: Page) -> ContactPage:
    """
    Open the contact page
    """

    contact_page: ContactPage = ContactPage(page)
    contact_page.open()
    expect(contact_page.send_button).to_be_enabled()
    return contact_page


def _sign_in_via_api(
    request: pytest.FixtureRequest,
    page: Page,
    api_request: APIRequestContext,
    username: str,
    password: str,
) -> None:
    # registered first, so a sign-in that fails halfway is still cleaned up
    request.addfinalizer(lambda: _sign_out_via_api(page.context, api_request))
    # context.request shares cookies with the browser, so the app's `token` cookie lands there
    AuthClient(page.context.request).login(username, password)


def _sign_out_via_api(context: BrowserContext, api_request: APIRequestContext) -> None:
    # no UI steps: the tab stays where the test left it for the failure screenshot.
    # A test that clicked "Log out" has no cookie left, so nothing is sent.
    for cookie in context.cookies(settings.base_url):
        if cookie["name"] == "token":
            AuthClient(api_request).logout(cookie["value"])
