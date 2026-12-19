"""Builder of valid users for the API."""

from typing import Literal, Self
from uuid import uuid4

from api.models.requests.user_request import UserRequest

_USERNAME_PREFIX: str = "recep-"
_DEFAULT_PASSWORD: str = "recep-pass-1"

# the roles as the staff header shows them
ADMIN_ROLE_LABEL: str = "Admin"
RECEPTIONIST_ROLE_LABEL: str = "Receptionist"

type _Role = Literal["admin", "receptionist"]


class UserBuilder:
    """
    Build a valid user, a receptionist with a unique username by default
    """

    def __init__(self) -> None:
        self._username: str = _USERNAME_PREFIX + uuid4().hex[:8]
        self._password: str = _DEFAULT_PASSWORD
        self._role: _Role = "receptionist"

    def with_username(self, username: str) -> Self:
        self._username = username
        return self

    def with_password(self, password: str) -> Self:
        self._password = password
        return self

    def with_role(self, role: _Role) -> Self:
        self._role = role
        return self

    def build(self) -> UserRequest:
        """
        Return the user as the body of POST /api/users
        """

        return UserRequest(username=self._username, password=self._password, role=self._role)
