"""User management: /api/users. Admin only."""

from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from hotel_app.models import User, UserIn, UserOut, UserUpdate
from hotel_app.security import require_role
from hotel_app.store import store

_ADMIN_ONLY: Callable[[User], User] = require_role("admin")
router: APIRouter = APIRouter(prefix="/api/users", dependencies=[Depends(_ADMIN_ONLY)])
_Admin = Annotated[User, Depends(_ADMIN_ONLY)]


def _ensure_not_self(user: User, admin: User) -> None:
    if user.id == admin.id:
        raise HTTPException(status.HTTP_409_CONFLICT, "you cannot change your own account")


@router.get("")
def list_users() -> list[UserOut]:
    users: list[User] = sorted(store.users.values(), key=lambda user: user.id)
    return [UserOut(**user.model_dump()) for user in users]


@router.post("", status_code=201)
def create_user(data: UserIn) -> UserOut:
    with store.lock:
        store.ensure_unique_username(data.username)
        user: User = User(id=store.next_user_id(), **data.model_dump())
        store.users[user.id] = user
    return UserOut(**user.model_dump())


@router.get("/{user_id}")
def get_user(user_id: int) -> UserOut:
    return UserOut(**store.get_user_or_404(user_id).model_dump())


@router.patch("/{user_id}")
def update_user(user_id: int, data: UserUpdate, admin: _Admin) -> UserOut:
    with store.lock:
        user: User = store.get_user_or_404(user_id)
        changes_role: bool = data.role is not None and data.role != user.role
        deactivates: bool = data.active is False and user.active
        if changes_role or deactivates:
            _ensure_not_self(user, admin)
            store.ensure_last_admin_stays(user)
        if data.role is not None:
            user.role = data.role
        if data.active is not None:
            user.active = data.active
        if not user.active:
            store.revoke_tokens(user.id)
    return UserOut(**user.model_dump())


@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int, admin: _Admin) -> Response:
    with store.lock:
        user: User = store.get_user_or_404(user_id)
        _ensure_not_self(user, admin)
        store.ensure_last_admin_stays(user)
        del store.users[user.id]
        store.revoke_tokens(user.id)
    return Response(status_code=204)
