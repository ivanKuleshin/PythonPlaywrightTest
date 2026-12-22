"""API fixtures: context and token, steps, and data that must exist before a page opens."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, Playwright

from api.clients.auth.login_client import LoginClient
from api.clients.auth.logout_client import LogoutClient
from api.models.requests.create_user_request import CreateUserRequest
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from api.models.responses.user_response import UserResponse
from api.steps.booking_steps import BookingSteps
from api.steps.contact_steps import ContactSteps
from api.steps.room_steps import RoomSteps
from api.steps.user_steps import UserSteps
from config import settings
from data_builders.user_builder import UserBuilder

# --- API context and token ---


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


# --- Steps: create data and clean it up ---


@pytest.fixture
def booking_steps(api_request: APIRequestContext) -> BookingSteps:
    """
    Steps that create bookings
    """

    return BookingSteps(api_request)


@pytest.fixture
def room_steps(api_request: APIRequestContext, auth_token: str) -> Iterator[RoomSteps]:
    """
    Steps that create rooms; everything is deleted after the test
    """

    steps: RoomSteps = RoomSteps(api_request, auth_token)
    yield steps
    steps.cleanup()


@pytest.fixture
def user_steps(api_request: APIRequestContext, auth_token: str) -> Iterator[UserSteps]:
    """
    Steps that create users; everything is deleted after the test
    """

    steps: UserSteps = UserSteps(api_request, auth_token)
    yield steps
    steps.cleanup()


@pytest.fixture
def contact_steps(api_request: APIRequestContext, auth_token: str) -> Iterator[ContactSteps]:
    """
    Steps that track contact messages; everything is deleted after the test
    """

    steps: ContactSteps = ContactSteps(api_request, auth_token)
    yield steps
    steps.cleanup()


# --- Preconditions: data that exists before a page is opened ---


@pytest.fixture
def api_room(room_steps: RoomSteps) -> RoomResponse:
    """
    A room that exists before the pages are opened
    """

    return room_steps.create_room()


@pytest.fixture
def api_booking(booking_steps: BookingSteps, api_room: RoomResponse) -> BookingResponse:
    """
    A booking of `api_room` that exists before the pages are opened
    """

    return booking_steps.create_booking(api_room.id)


@pytest.fixture
def receptionist_data() -> CreateUserRequest:
    """
    The data of a receptionist with a unique username; `api_receptionist` creates the user
    """

    return UserBuilder().build()


@pytest.fixture
def api_receptionist(receptionist_data: CreateUserRequest, user_steps: UserSteps) -> UserResponse:
    """
    A receptionist that exists before the pages are opened.

    Request it, or a fixture built on it, before `login_page`, so the browser signs out before
    the user is deleted.
    """

    return user_steps.create_user(receptionist_data)


@pytest.fixture
def api_receptionist_credentials(
    receptionist_data: CreateUserRequest, api_receptionist: UserResponse
) -> CreateUserRequest:
    """
    The credentials of an existing receptionist.

    Request it before `login_page`, so the browser signs out before the user is deleted.
    """

    return receptionist_data


@pytest.fixture
def api_disabled_receptionist_credentials(
    api_receptionist_credentials: CreateUserRequest,
    api_receptionist: UserResponse,
    user_steps: UserSteps,
) -> CreateUserRequest:
    """
    The credentials of a receptionist whose account is turned off
    """

    user_steps.disable_user(api_receptionist.id)
    return api_receptionist_credentials
