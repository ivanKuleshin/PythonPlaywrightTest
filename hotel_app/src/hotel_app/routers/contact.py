"""Contact messages: /api/contact. Anyone can send one; only admins read or delete them."""

import threading
from datetime import UTC, datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field

from hotel_app.models import User
from hotel_app.security import require_role

Topic = Literal["Booking", "Billing", "Feedback", "Other"]

router: APIRouter = APIRouter(prefix="/api/contact")
_Admin = Annotated[User, Depends(require_role("admin"))]


class ContactIn(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=60)]
    email: Annotated[str, Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=254)]
    topic: Topic
    message: Annotated[str, Field(min_length=10, max_length=1000)]


class ContactMessage(ContactIn):
    id: int
    created_at: str


# This router owns its data, so it does not touch the shared store.
_lock: threading.Lock = threading.Lock()
_messages: dict[int, ContactMessage] = {}
_last_id: int = 0


@router.post("", status_code=201)
def send_message(data: ContactIn) -> ContactMessage:
    global _last_id
    with _lock:
        _last_id += 1
        message: ContactMessage = ContactMessage(
            id=_last_id,
            created_at=datetime.now(UTC).isoformat(timespec="seconds"),
            **data.model_dump(),
        )
        _messages[message.id] = message
    return message


@router.get("")
def list_messages(_admin: _Admin) -> list[ContactMessage]:
    with _lock:
        return sorted(_messages.values(), key=lambda message: message.id)


@router.delete("/{message_id}", status_code=204)
def delete_message(message_id: int, _admin: _Admin) -> Response:
    with _lock:
        if _messages.pop(message_id, None) is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "message not found")
    return Response(status_code=204)
