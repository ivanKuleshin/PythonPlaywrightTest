"""Fixtures for the browser UI tests."""

import contextlib
from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, BrowserContext, Page, Playwright, expect

from api.clients.create_booking_client import CreateBookingClient
from api.clients.create_room_client import CreateRoomClient
from api.clients.create_user_client import CreateUserClient
from api.clients.delete_booking_client import DeleteBookingClient
from api.clients.delete_contact_message_client import DeleteContactMessageClient
from api.clients.delete_room_client import DeleteRoomClient
from api.clients.delete_user_client import DeleteUserClient
from api.clients.get_bookings_client import GetBookingsClient
from api.clients.get_contact_messages_client import GetContactMessagesClient
from api.clients.get_room_by_number_client import GetRoomByNumberClient
from api.clients.get_users_client import GetUsersClient
from api.clients.login_client import LoginClient
from api.clients.logout_client import LogoutClient
from api.clients.update_user_client import UpdateUserClient
from api.constants.exceptions import NotFound, ValidationFailed
from api.models.requests.create_booking_request import CreateBookingRequest
from api.models.requests.create_room_request import CreateRoomRequest
from api.models.requests.create_user_request import CreateUserRequest
from api.models.responses.booking_response import BookingResponse
from api.models.responses.contact_message_response import ContactMessageResponse
from api.models.responses.room_response import RoomResponse
from api.models.responses.user_response import UserResponse
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.admin_users_page_assertions import AdminUsersPageAssertions
from assertions.login_page_assertions import LoginPageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from assertions.receptionist_rooms_page_assertions import ReceptionistRoomsPageAssertions
from config import settings
from data_builders.booking_builder import BookingBuilder
from data_builders.room_builder import RoomBuilder
from data_builders.user_builder import UserBuilder
from pages.models.room_form_model import Amenity, RoomType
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
def second_login_page(second_context: BrowserContext) -> Iterator[LoginPage]:
    """
    Like `login_page`, but in a second browser session
    """

    second_login_page: LoginPage = LoginPage(second_context.new_page())
    second_login_page.open()
    LoginPageAssertions(second_login_page).is_ready()

    yield second_login_page

    _sign_out(second_login_page.page)


@pytest.fixture
def admin_users_page(
    receptionist_user: UserResponse, second_login_page: LoginPage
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
    users.has_user(receptionist_user.username)
    return admin_users_page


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
    receptionist: CreateUserRequest, login_page: LoginPage, page: Page
) -> ReceptionistRoomsPage:
    """
    Sign in as a new receptionist and wait for the rooms page
    """

    login_page.login(receptionist.username, receptionist.password)
    receptionist_rooms_page: ReceptionistRoomsPage = ReceptionistRoomsPage(page)
    ReceptionistRoomsPageAssertions(receptionist_rooms_page).is_ready()
    return receptionist_rooms_page


@pytest.fixture(scope="session")
def api_request(playwright: Playwright) -> Iterator[APIRequestContext]:
    """
    One API context per worker for setup and cleanup calls; it sends tokens only as headers
    """

    request: APIRequestContext = playwright.request.new_context(base_url=settings.base_url)
    yield request
    request.dispose()


@pytest.fixture
def created_room_numbers(api_request: APIRequestContext, auth_token: str) -> Iterator[list[str]]:
    """
    Collect the numbers of rooms a test creates through the UI and delete them afterwards
    """

    numbers: list[str] = []

    yield numbers

    for number in numbers:
        # a number that is not valid at all (such as spaces) is rejected with 422: nothing to delete
        with contextlib.suppress(NotFound, ValidationFailed):
            room: RoomResponse = GetRoomByNumberClient(api_request).get_room(number)
            DeleteRoomClient(api_request).delete_room(room.id, auth_token)


@pytest.fixture
def existing_room(
    api_request: APIRequestContext, auth_token: str, created_room_numbers: list[str]
) -> RoomResponse:
    """
    Create a room through the API; it is deleted after the test unless the test deleted it
    """

    room: RoomResponse = CreateRoomClient(api_request).create_room(
        RoomBuilder().build(), auth_token
    )
    created_room_numbers.append(room.number)
    return room


@pytest.fixture
def other_room(
    api_request: APIRequestContext, auth_token: str, created_room_numbers: list[str]
) -> RoomResponse:
    """
    Create a second room through the API, for tests that need two rooms
    """

    room: RoomResponse = CreateRoomClient(api_request).create_room(
        RoomBuilder().build(), auth_token
    )
    created_room_numbers.append(room.number)
    return room


@pytest.fixture
def detailed_room(
    api_request: APIRequestContext, auth_token: str, created_room_numbers: list[str]
) -> RoomResponse:
    """
    Create a room through the API with every field set to a non-default value
    """

    request: CreateRoomRequest = (
        RoomBuilder()
        .with_type(RoomType.SUITE)
        .with_price(250)
        .with_accessible(True)
        .with_description("Test room")
        .with_max_guests(4)
        .with_amenities(Amenity.WIFI, Amenity.SEA_VIEW)
        .build()
    )
    room: RoomResponse = CreateRoomClient(api_request).create_room(request, auth_token)
    created_room_numbers.append(room.number)
    return room


@pytest.fixture
def booked_room(
    api_request: APIRequestContext, auth_token: str, existing_room: RoomResponse
) -> Iterator[BookingResponse]:
    """
    Book the existing room through the API and delete the booking before the room is deleted
    """

    booking_request: CreateBookingRequest = BookingBuilder(existing_room.id).build()
    booking: BookingResponse = CreateBookingClient(api_request).create_booking(booking_request)

    yield booking

    with contextlib.suppress(NotFound):
        DeleteBookingClient(api_request).delete_booking(booking.id, auth_token)


@pytest.fixture
def booked_other_room(
    api_request: APIRequestContext, auth_token: str, other_room: RoomResponse
) -> Iterator[BookingResponse]:
    """
    Book the second room through the API and delete the booking before the room is deleted
    """

    booking_request: CreateBookingRequest = BookingBuilder(other_room.id).build()
    booking: BookingResponse = CreateBookingClient(api_request).create_booking(booking_request)

    yield booking

    with contextlib.suppress(NotFound):
        DeleteBookingClient(api_request).delete_booking(booking.id, auth_token)


@pytest.fixture
def new_receptionist() -> CreateUserRequest:
    """
    The data of a receptionist with a unique username; `receptionist_user` creates the user
    """

    return UserBuilder().build()


@pytest.fixture
def receptionist_user(
    new_receptionist: CreateUserRequest, api_request: APIRequestContext, auth_token: str
) -> Iterator[UserResponse]:
    """
    Create the receptionist through the API and delete the user after the test
    """

    user: UserResponse = CreateUserClient(api_request).create_user(new_receptionist, auth_token)

    yield user

    # the test may have deleted the user already
    with contextlib.suppress(NotFound):
        DeleteUserClient(api_request).delete_user(user.id, auth_token)


@pytest.fixture
def receptionist(
    new_receptionist: CreateUserRequest, receptionist_user: UserResponse
) -> CreateUserRequest:
    """
    The credentials of an existing receptionist.

    Request it before `login_page`, so the browser signs out before the user is deleted.
    """

    return new_receptionist


@pytest.fixture
def disabled_receptionist(
    receptionist: CreateUserRequest,
    receptionist_user: UserResponse,
    api_request: APIRequestContext,
    auth_token: str,
) -> CreateUserRequest:
    """
    The credentials of a receptionist whose account is turned off
    """

    UpdateUserClient(api_request).update_user(
        receptionist_user.id, UserBuilder().with_active(False).build_update(), auth_token
    )
    return receptionist


@pytest.fixture
def created_contact_names(api_request: APIRequestContext, auth_token: str) -> Iterator[list[str]]:
    """
    Collect the sender names of contact messages a test sends through the UI and delete them
    afterwards
    """

    names: list[str] = []

    yield names

    messages: list[ContactMessageResponse] = GetContactMessagesClient(
        api_request
    ).get_contact_messages(auth_token)
    for message in messages:
        if message.name in names:
            with contextlib.suppress(NotFound):
                DeleteContactMessageClient(api_request).delete_contact_message(
                    message.id, auth_token
                )


@pytest.fixture
def room_bookings_cleanup(
    api_request: APIRequestContext, auth_token: str, existing_room: RoomResponse
) -> Iterator[RoomResponse]:
    """
    Return the existing room and, after the test, delete every booking made for it,
    so the room itself can be deleted (a room with bookings answers 409)
    """

    yield existing_room

    bookings: list[BookingResponse] = GetBookingsClient(api_request).get_bookings(
        existing_room.id, auth_token
    )
    for booking in bookings:
        with contextlib.suppress(NotFound):
            DeleteBookingClient(api_request).delete_booking(booking.id, auth_token)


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
def created_usernames(api_request: APIRequestContext, auth_token: str) -> Iterator[list[str]]:
    """
    Collect the usernames a test adds through the UI and delete those users afterwards
    """

    usernames: list[str] = []

    yield usernames

    users: list[UserResponse] = GetUsersClient(api_request).get_users(auth_token)
    for user in users:
        if user.username in usernames:
            with contextlib.suppress(NotFound):
                DeleteUserClient(api_request).delete_user(user.id, auth_token)


@pytest.fixture
def signed_in_admin_users_page(admin_rooms_page: AdminRoomsPage) -> AdminUsersPage:
    """
    Open the users page as the signed-in admin of the test
    """

    admin_rooms_page.header.open_users()
    users_page: AdminUsersPage = AdminUsersPage(admin_rooms_page.page)
    AdminUsersPageAssertions(users_page).is_ready()
    return users_page
