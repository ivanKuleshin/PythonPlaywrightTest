"""User data fixtures."""

import contextlib
from collections.abc import Callable, Iterator

import pytest
from playwright.sync_api import APIRequestContext

from api.clients.users.create_user_client import CreateUserClient
from api.clients.users.delete_user_client import DeleteUserClient
from api.clients.users.get_users_client import GetUsersClient
from api.clients.users.update_user_client import UpdateUserClient
from api.constants.exceptions import NotFound
from api.models.requests.create_user_request import CreateUserRequest
from api.models.responses.user_response import UserResponse
from data_builders.user_builder import UserBuilder

type CreateUser = Callable[[CreateUserRequest], UserResponse]


@pytest.fixture
def receptionist_data() -> CreateUserRequest:
    """
    The data of a receptionist with a unique username; `api_receptionist` creates the user
    """

    return UserBuilder().build()


@pytest.fixture
def api_create_user(api_request: APIRequestContext, auth_token: str) -> Iterator[CreateUser]:
    """
    Return a function that creates a user through the API; the users are deleted after the test.

    Request it, or a fixture built on it, before `login_page`, so the browser signs out before
    the users are deleted.
    """

    created_ids: list[int] = []

    def _create(request: CreateUserRequest) -> UserResponse:
        user: UserResponse = CreateUserClient(api_request).create_user(request, auth_token)
        created_ids.append(user.id)
        return user

    yield _create

    # the test may have deleted a user already
    for user_id in created_ids:
        with contextlib.suppress(NotFound):
            DeleteUserClient(api_request).delete_user(user_id, auth_token)


@pytest.fixture
def api_receptionist(
    receptionist_data: CreateUserRequest, api_create_user: CreateUser
) -> UserResponse:
    """
    Create the receptionist through the API; the user is deleted after the test
    """

    return api_create_user(receptionist_data)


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
    api_request: APIRequestContext,
    auth_token: str,
) -> CreateUserRequest:
    """
    The credentials of a receptionist whose account is turned off
    """

    UpdateUserClient(api_request).update_user(
        api_receptionist.id, UserBuilder().with_active(False).build_update(), auth_token
    )
    return api_receptionist_credentials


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
