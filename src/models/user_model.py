"""Test model of a user: what the API returns, plus the password to sign in with."""

from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass(frozen=True)
class UserModel:
    """A user that exists in the app, as a test knows it"""

    id: int
    username: str
    password: str
    role: str
    read_active: Callable[[], bool] = field(repr=False, compare=False)

    @property
    def active(self) -> bool:
        """
        Ask the app whether the account is on right now
        """

        return self.read_active()
