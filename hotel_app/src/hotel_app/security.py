"""Token checks used by protected API routes and pages."""

from fastapi import HTTPException, Request, status

from hotel_app.store import store


def cookie_token(request: Request) -> str:
    return request.cookies.get("token", "")


def has_valid_cookie(request: Request) -> bool:
    """Pages only trust the cookie, since a browser never sends a Bearer header."""

    return cookie_token(request) in store.tokens


def require_auth(request: Request) -> None:
    """API dependency: accept a Bearer header or the cookie, otherwise answer 401."""

    header: str = request.headers.get("authorization", "")
    token: str = header.removeprefix("Bearer ").strip() or cookie_token(request)
    if token not in store.tokens:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "authentication required")
