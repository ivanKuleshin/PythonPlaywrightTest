"""Login, logout and the current user: /api/auth/*."""

import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from hotel_app.models import Credentials, User, UserOut
from hotel_app.security import cookie_token, current_user
from hotel_app.store import store

router: APIRouter = APIRouter(prefix="/api/auth")


@router.post("/login")
def login(creds: Credentials, response: Response) -> dict[str, str]:
    with store.lock:
        user: User | None = store.find_user(creds.username)
        # Compare against an empty password for unknown users, so both failures look the same.
        expected: str = user.password if user else ""
        password_ok: bool = secrets.compare_digest(creds.password.encode(), expected.encode())
        if user is None or not password_ok:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid username or password")
        if not user.active:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "account is disabled")
        token: str = secrets.token_urlsafe(24)
        store.tokens[token] = user.id
    response.set_cookie("token", token, httponly=True, samesite="strict")
    return {"token": token}


@router.post("/logout")
def logout(request: Request, response: Response) -> dict[str, bool]:
    store.tokens.pop(cookie_token(request), None)
    response.delete_cookie("token")
    return {"ok": True}


@router.get("/me")
def me(user: Annotated[User, Depends(current_user)]) -> UserOut:
    return UserOut(**user.model_dump())
