"""API fixtures: context and token, steps, and data that must exist before a page opens."""

from collections.abc import Iterator
from dataclasses import replace

import pytest
from playwright.sync_api import APIRequestContext, Playwright

from api.clients.auth.login_client import LoginClient
from api.clients.auth.logout_client import LogoutClient
from api.models.requests.create_user_request import CreateUserRequest
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from api.models.responses.user_response import UserResponse
from api.steps.booking_steps_api import BookingStepsApi
from api.steps.contact_steps_api import ContactStepsApi
from api.steps.room_steps_api import RoomStepsApi
from api.steps.user_steps_api import UserStepsApi
from config import settings
from data_builders.user_builder import UserBuilder
from models.user_model import UserModel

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
def booking_steps_api(api_request: APIRequestContext) -> BookingStepsApi:
    """
    Steps that create bookings
    """

    return BookingStepsApi(api_request)


@pytest.fixture
def room_steps_api(api_request: APIRequestContext, auth_token: str) -> Iterator[RoomStepsApi]:
    """
    Steps that create rooms; everything is deleted after the test
    """

    steps: RoomStepsApi = RoomStepsApi(api_request, auth_token)
    yield steps
    steps.cleanup()


@pytest.fixture
def user_steps_api(api_request: APIRequestContext, auth_token: str) -> Iterator[UserStepsApi]:
    """
    Steps that create users; everything is deleted after the test
    """

    steps: UserStepsApi = UserStepsApi(api_request, auth_token)
    yield steps
    steps.cleanup()


@pytest.fixture
def contact_steps_api(api_request: APIRequestContext, auth_token: str) -> Iterator[ContactStepsApi]:
    """
    Steps that track contact messages; everything is deleted after the test
    """

    steps: ContactStepsApi = ContactStepsApi(api_request, auth_token)
    yield steps
    steps.cleanup()


# --- Preconditions: data that exists before a page is opened ---


@pytest.fixture
def api_room(room_steps_api: RoomStepsApi) -> RoomResponse:
    """
    A room that exists before the pages are opened
    """

    return room_steps_api.create_room()


@pytest.fixture
def api_booking(booking_steps_api: BookingStepsApi, api_room: RoomResponse) -> BookingResponse:
    """
    A booking of `api_room` that exists before the pages are opened
    """

    return booking_steps_api.create_booking(api_room.id)


@pytest.fixture
def api_receptionist(user_steps_api: UserStepsApi) -> UserModel:
    """
    A receptionist that exists before the pages are opened.

    Request it before `login_page`, so the browser signs out before the user is deleted.
    """

    data: CreateUserRequest = UserBuilder().build()
    created: UserResponse = user_steps_api.create_user(data)
    return UserModel(
        id=created.id,
        username=data.username,
        password=data.password,
        role=created.role,
        active=created.active,
    )


@pytest.fixture
def api_disabled_receptionist(
    api_receptionist: UserModel, user_steps_api: UserStepsApi
) -> UserModel:
    """
    A receptionist whose account is turned off
    """

    user_steps_api.disable_user(api_receptionist.id)
    return replace(api_receptionist, active=False)
