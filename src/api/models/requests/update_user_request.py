"""Request model of PATCH /api/users/{id}."""

from typing import Literal

from pydantic import BaseModel


class UpdateUserRequest(BaseModel):
    """Body of PATCH /api/users/{id}; a field left as None is not sent"""

    role: Literal["admin", "receptionist"] | None = None
    active: bool | None = None
