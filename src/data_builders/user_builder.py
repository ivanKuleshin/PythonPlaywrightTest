"""Builder of valid users for the API."""

from typing import Literal, Self, cast
from uuid import uuid4

from api.models.requests.create_user_request import CreateUserRequest
from api.models.requests.update_user_request import UpdateUserRequest

_USERNAME_PREFIX: str = "recep-"
_DEFAULT_PASSWORD: str = "recep-pass-1"

# the roles as the staff header shows them
ADMIN_ROLE_LABEL: str = "Admin"
RECEPTIONIST_ROLE_LABEL: str = "Receptionist"

# a password that no test user has
WRONG_PASSWORD: str = "wrong-password"

# the messages of a rejected sign in
INVALID_CREDENTIALS_MESSAGE: str = "invalid username or password"
ACCOUNT_DISABLED_MESSAGE: str = "account is disabled"

type _Role = Literal["admin", "receptionist"]


class UserBuilder:
    """
    Build a valid user, a receptionist with a unique username by default
    """

    def __init__(self) -> None:
        self._username: str = _USERNAME_PREFIX + uuid4().hex[:8]
        self._password: str = _DEFAULT_PASSWORD
        self._role: _Role = "receptionist"
        self._active: bool = True

    def with_username(self, username: str) -> Self:
        self._username = username
        return self

    def with_password(self, password: str) -> Self:
        self._password = password
        return self

    def with_role(self, role: _Role) -> Self:
        self._role = role
        return self

    def with_active(self, active: bool) -> Self:
        self._active = active
        return self

    def build(self) -> CreateUserRequest:
        """
        Return the user as the body of POST /api/users
        """

        return CreateUserRequest(
            username=self._username,
            password=self._password,
            # cast only tells PyCharm the type; the value and Pydantic validation are unchanged
            role=cast(_Role, self._role),
        )

    def build_update(self) -> UpdateUserRequest:
        """
        Return the account state as the body of PATCH /api/users/{id}
        """

        return UpdateUserRequest(active=self._active)
