"""Test model of a user: what the API returns, plus the password to sign in with."""

from dataclasses import dataclass


@dataclass
class UserModel:
    """A user that exists in the app, as a test knows it"""

    id: int
    username: str
    password: str
    role: str
    active: bool
