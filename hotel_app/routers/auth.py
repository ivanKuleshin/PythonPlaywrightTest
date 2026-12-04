"""Login and logout: /api/auth/*."""

import secrets

from fastapi import APIRouter, HTTPException, Request, Response, status

from hotel_app.config import ADMIN_PASSWORD, ADMIN_USER
from hotel_app.models import Credentials
from hotel_app.security import cookie_token
from hotel_app.store import store

router: APIRouter = APIRouter(prefix="/api/auth")


@router.post("/login")
def login(creds: Credentials, response: Response) -> dict[str, str]:
    user_ok: bool = secrets.compare_digest(creds.username, ADMIN_USER)
    password_ok: bool = secrets.compare_digest(creds.password, ADMIN_PASSWORD)
    if not (user_ok and password_ok):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid username or password")
    token: str = secrets.token_urlsafe(24)
    store.tokens.add(token)
    response.set_cookie("token", token, httponly=True, samesite="strict")
    return {"token": token}


@router.post("/logout")
def logout(request: Request, response: Response) -> dict[str, bool]:
    store.tokens.discard(cookie_token(request))
    response.delete_cookie("token")
    return {"ok": True}
