"""Request model of POST /api/auth/login."""

from pydantic import BaseModel


class LoginRequest(BaseModel):
    """Body of POST /api/auth/login"""

    username: str
    password: str
