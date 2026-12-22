"""Steps that prepare users and remove them after a test."""

import contextlib

from playwright.sync_api import APIRequestContext

from api.clients.users.create_user_client import CreateUserClient
from api.clients.users.delete_user_client import DeleteUserClient
from api.clients.users.get_users_client import GetUsersClient
from api.clients.users.update_user_client import UpdateUserClient
from api.constants.exceptions import NotFound
from api.models.requests.create_user_request import CreateUserRequest
from api.models.responses.user_response import UserResponse
from data_builders.user_builder import UserBuilder


class UserSteps:
    """
    Create users for one test and delete them all with `cleanup()`
    """

    def __init__(self, request: APIRequestContext, token: str) -> None:
        self._request: APIRequestContext = request
        self._token: str = token
        self._usernames: list[str] = []

    def create_user(self, user: CreateUserRequest | None = None) -> UserResponse:
        """
        Create the given user, or a default receptionist
        """

        created: UserResponse = CreateUserClient(self._request).create_user(
            user or UserBuilder().build(), self._token
        )
        self.track_user(created.username)
        return created

    def get_user(self, user_id: int) -> UserResponse:
        """
        Return the user as the app has it now
        """

        users: list[UserResponse] = GetUsersClient(self._request).get_users(self._token)
        return next(user for user in users if user.id == user_id)

    def disable_user(self, user_id: int) -> None:
        """
        Turn a user's account off
        """

        UpdateUserClient(self._request).update_user(
            user_id, UserBuilder().with_active(False).build_update(), self._token
        )
        assert self.get_user(user_id).active == False

    def track_user(self, username: str) -> None:
        """
        Register a user the test adds through the UI, so it is deleted too
        """

        self._usernames.append(username)

    def cleanup(self) -> None:
        """
        Delete the tracked users that still exist
        """

        if not self._usernames:
            return
        users: list[UserResponse] = GetUsersClient(self._request).get_users(self._token)
        for user in users:
            if user.username in self._usernames:
                with contextlib.suppress(NotFound):
                    DeleteUserClient(self._request).delete_user(user.id, self._token)
