"""Request model of POST /api/users."""

from typing import Literal

from pydantic import BaseModel


class CreateUserRequest(BaseModel):
    """Body of POST /api/users"""

    username: str
    password: str
    role: Literal["admin", "receptionist"]
