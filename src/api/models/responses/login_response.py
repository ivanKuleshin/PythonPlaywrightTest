"""Response model of POST /api/auth/login."""

from pydantic import BaseModel


class LoginResponse(BaseModel):
    """Body of a successful POST /api/auth/login; only the token is used by the tests"""

    token: str
