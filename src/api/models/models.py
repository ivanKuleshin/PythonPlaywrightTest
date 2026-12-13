"""Request and response models, written from hotel_app/README.md (never imported from hotel_app)."""

from typing import Literal

from pydantic import BaseModel


class LoginRequest(BaseModel):
    """Body of POST /api/auth/login"""

    username: str
    password: str


class LoginResponse(BaseModel):
    """Body of a successful POST /api/auth/login; only the token is used by the tests"""

    token: str


class LogoutResponse(BaseModel):
    """Body of a successful POST /api/auth/logout"""

    ok: Literal[True]
