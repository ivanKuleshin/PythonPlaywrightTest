"""Response model of the users endpoints."""

from typing import Literal

from pydantic import BaseModel


class UserResponse(BaseModel):
    """A user as the API returns it (never with the password)"""

    id: int
    username: str
    role: Literal["admin", "receptionist"]
    active: bool
