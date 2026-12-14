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


class RoomRequest(BaseModel):
    """Body of POST /api/rooms"""

    number: str
    type: str
    price: int
    accessible: bool = False
    description: str = ""
    max_guests: int = 2
    amenities: list[str] = []


class Room(RoomRequest):
    """A room as the API returns it"""

    id: int


class BookingRequest(BaseModel):
    """Body of POST /api/bookings; dates are ISO strings (YYYY-MM-DD)"""

    room_id: int
    guest_name: str
    checkin: str
    checkout: str


class Booking(BookingRequest):
    """A booking as the API returns it"""

    id: int
    reference: str


class UserRequest(BaseModel):
    """Body of POST /api/users"""

    username: str
    password: str
    role: Literal["admin", "receptionist"]


class User(BaseModel):
    """A user as the API returns it (never with the password)"""

    id: int
    username: str
    role: Literal["admin", "receptionist"]
    active: bool
