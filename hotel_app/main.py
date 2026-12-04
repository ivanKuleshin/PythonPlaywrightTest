"""
Hotel app: the system under test for this framework.

A small FastAPI application with an in-memory store (no database), so every start is
clean and every test run is offline and deterministic.

Business rules:
* room numbers are unique
* a booking needs a checkout date after the checkin date
* bookings of the same room may not overlap (back-to-back stays are allowed)
* a room that has bookings cannot be deleted
* creating, changing, and deleting rooms requires a logged-in admin
"""

import asyncio
import os
import secrets
from collections.abc import Awaitable, Callable
from datetime import date
from itertools import count
from pathlib import Path
from threading import Lock
from typing import Self

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel, Field, field_validator, model_validator

STATIC_DIR: Path = Path(__file__).parent / "static"

# Demo-only credentials; override them with environment variables.
ADMIN_USER: str = os.environ.get("HOTEL_ADMIN_USER", "admin")
ADMIN_PASSWORD: str = os.environ.get("HOTEL_ADMIN_PASSWORD", "hotel-demo")

ROOM_TYPES: tuple[str, ...] = ("Single", "Double", "Twin", "Family", "Suite")


class RoomIn(BaseModel):
    number: str = Field(min_length=1, max_length=10, pattern=r"^[A-Za-z0-9-]+$")
    type: str
    price: int = Field(gt=0, le=10_000)
    accessible: bool = False

    @field_validator("type")
    @classmethod
    def known_type(cls, value: str) -> str:
        if value not in ROOM_TYPES:
            raise ValueError(f"type must be one of {', '.join(ROOM_TYPES)}")
        return value


class Room(RoomIn):
    id: int


class BookingIn(BaseModel):
    room_id: int
    guest_name: str = Field(min_length=2, max_length=60)
    checkin: date
    checkout: date

    @model_validator(mode="after")
    def checkout_after_checkin(self) -> Self:
        if self.checkout <= self.checkin:
            raise ValueError("checkout must be after checkin")
        return self


class Booking(BookingIn):
    id: int


class Credentials(BaseModel):
    username: str
    password: str


class Store:
    """In-memory data guarded by a lock, so parallel test workers cannot corrupt it."""

    def __init__(self) -> None:
        self.lock: Lock = Lock()
        self.rooms: dict[int, Room] = {}
        self.bookings: dict[int, Booking] = {}
        self.tokens: set[str] = set()
        self._room_ids = count(1)
        self._booking_ids = count(1)

    def next_room_id(self) -> int:
        return next(self._room_ids)

    def next_booking_id(self) -> int:
        return next(self._booking_ids)


store: Store = Store()
app: FastAPI = FastAPI(title="Hotel app (system under test)")


@app.middleware("http")
async def injected_latency(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Optional API delay (HOTEL_LATENCY_MS) to prove tests have no timing assumptions."""

    delay_ms: int = int(os.environ.get("HOTEL_LATENCY_MS", "0") or 0)
    if delay_ms and request.url.path.startswith("/api/"):
        await asyncio.sleep(delay_ms / 1000)
    return await call_next(request)


def require_auth(request: Request) -> None:
    header: str = request.headers.get("authorization", "")
    token: str = header.removeprefix("Bearer ").strip() or request.cookies.get("token", "")
    if token not in store.tokens:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "authentication required")


# ----------------------------------------------------------------- auth


@app.post("/api/auth/login")
def login(creds: Credentials, response: Response) -> dict[str, str]:
    user_ok: bool = secrets.compare_digest(creds.username, ADMIN_USER)
    password_ok: bool = secrets.compare_digest(creds.password, ADMIN_PASSWORD)
    if not (user_ok and password_ok):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid username or password")
    token: str = secrets.token_urlsafe(24)
    store.tokens.add(token)
    response.set_cookie("token", token, httponly=True, samesite="strict")
    return {"token": token}


@app.post("/api/auth/logout")
def logout(request: Request, response: Response) -> dict[str, bool]:
    store.tokens.discard(request.cookies.get("token", ""))
    response.delete_cookie("token")
    return {"ok": True}


# ----------------------------------------------------------------- rooms


@app.get("/api/rooms")
def list_rooms() -> list[Room]:
    return sorted(store.rooms.values(), key=lambda room: room.id)


@app.get("/api/rooms/{room_id}")
def get_room(room_id: int) -> Room:
    if room_id not in store.rooms:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "room not found")
    return store.rooms[room_id]


def ensure_unique_number(number: str, exclude_id: int | None = None) -> None:
    if any(room.number == number and room.id != exclude_id for room in store.rooms.values()):
        raise HTTPException(status.HTTP_409_CONFLICT, f"room {number} already exists")


@app.post("/api/rooms", status_code=201, dependencies=[Depends(require_auth)])
def create_room(data: RoomIn) -> Room:
    with store.lock:
        ensure_unique_number(data.number)
        room: Room = Room(id=store.next_room_id(), **data.model_dump())
        store.rooms[room.id] = room
    return room


@app.put("/api/rooms/{room_id}", dependencies=[Depends(require_auth)])
def update_room(room_id: int, data: RoomIn) -> Room:
    with store.lock:
        get_room(room_id)
        ensure_unique_number(data.number, exclude_id=room_id)
        room: Room = Room(id=room_id, **data.model_dump())
        store.rooms[room_id] = room
    return room


@app.delete("/api/rooms/{room_id}", status_code=204, dependencies=[Depends(require_auth)])
def delete_room(room_id: int) -> Response:
    with store.lock:
        get_room(room_id)
        if any(booking.room_id == room_id for booking in store.bookings.values()):
            raise HTTPException(status.HTTP_409_CONFLICT, "room has bookings")
        del store.rooms[room_id]
    return Response(status_code=204)


# ----------------------------------------------------------------- bookings


@app.get("/api/bookings", dependencies=[Depends(require_auth)])
def list_bookings(room_id: int | None = None) -> list[Booking]:
    bookings: list[Booking] = sorted(store.bookings.values(), key=lambda booking: booking.id)
    return [booking for booking in bookings if room_id is None or booking.room_id == room_id]


@app.post("/api/bookings", status_code=201)
def create_booking(data: BookingIn) -> Booking:
    with store.lock:
        get_room(data.room_id)
        for existing in store.bookings.values():
            overlaps: bool = data.checkin < existing.checkout and existing.checkin < data.checkout
            if existing.room_id == data.room_id and overlaps:
                raise HTTPException(
                    status.HTTP_409_CONFLICT, "room is already booked for these dates"
                )
        booking: Booking = Booking(id=store.next_booking_id(), **data.model_dump())
        store.bookings[booking.id] = booking
    return booking


@app.delete("/api/bookings/{booking_id}", status_code=204, dependencies=[Depends(require_auth)])
def delete_booking(booking_id: int) -> Response:
    with store.lock:
        if store.bookings.pop(booking_id, None) is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "booking not found")
    return Response(status_code=204)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# ----------------------------------------------------------------- pages


@app.get("/")
def home() -> RedirectResponse:
    return RedirectResponse("/admin/rooms")


@app.get("/login")
def login_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "login.html")


@app.get("/admin/rooms")
def rooms_page(request: Request) -> Response:
    if request.cookies.get("token", "") not in store.tokens:
        return RedirectResponse("/login?next=/admin/rooms")
    # no-store: after logout the browser must not show this page from its cache.
    return FileResponse(STATIC_DIR / "rooms.html", headers={"Cache-Control": "no-store"})


@app.get("/favicon.ico")
def favicon() -> FileResponse:
    # Browsers ask for /favicon.ico by default, so serve the same SVG icon there.
    return FileResponse(STATIC_DIR / "favicon.svg", media_type="image/svg+xml")


@app.get("/static/{name}")
def static_file(name: str) -> FileResponse:
    path: Path = (STATIC_DIR / name).resolve()
    if path.parent != STATIC_DIR.resolve() or not path.is_file():
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    return FileResponse(path)
