"""Response model of POST /api/auth/logout."""

from typing import Literal

from pydantic import BaseModel


class LogoutResponse(BaseModel):
    """Body of a successful POST /api/auth/logout"""

    ok: Literal[True]
