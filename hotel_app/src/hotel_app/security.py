"""Token checks used by protected API routes and pages."""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from hotel_app.models import Role, User
from hotel_app.store import store


def cookie_token(request: Request) -> str:
    return request.cookies.get("token", "")


def has_valid_cookie(request: Request) -> bool:
    """Pages only trust the cookie, since a browser never sends a Bearer header."""

    return cookie_token(request) in store.tokens


def cookie_user(request: Request) -> User | None:
    """The user of the cookie's token, or None; used by pages."""

    user_id: int | None = store.tokens.get(cookie_token(request))
    return store.users.get(user_id) if user_id is not None else None


def current_user(request: Request) -> User:
    """API dependency: accept a Bearer header or the cookie, otherwise answer 401."""

    header: str = request.headers.get("authorization", "")
    token: str = header.removeprefix("Bearer ").strip() or cookie_token(request)
    user_id: int | None = store.tokens.get(token)
    user: User | None = store.users.get(user_id) if user_id is not None else None
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "authentication required")
    return user


def require_role(*roles: Role) -> Callable[[User], User]:
    """API dependency factory: 401 when not signed in, 403 when the role is not allowed."""

    def check(user: Annotated[User, Depends(current_user)]) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "insufficient permissions")
        return user

    return check
