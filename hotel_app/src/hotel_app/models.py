"""Request and response models; Pydantic validation turns invalid data into 422."""

from datetime import date
from typing import Literal, Self

from pydantic import BaseModel, Field, ValidationInfo, field_validator, model_validator

from hotel_app.config import AMENITIES, ROOM_TYPES


class RoomIn(BaseModel):
    number: str = Field(min_length=1, max_length=10, pattern=r"^[A-Za-z0-9-]+$")
    type: str
    price: int = Field(gt=0, le=10_000)
    accessible: bool = False
    description: str = Field(default="", max_length=500)
    max_guests: int = Field(default=2, ge=1, le=6)
    amenities: list[str] = []
    # A stay must fit between these dates; None leaves that side open.
    available_from: date | None = None
    available_to: date | None = None

    @field_validator("available_to")
    @classmethod
    def window_in_order(cls, value: date | None, info: ValidationInfo) -> date | None:
        start: date | None = info.data.get("available_from")
        if value is not None and start is not None and value <= start:
            raise ValueError("must be after Available from")
        return value

    @field_validator("amenities")
    @classmethod
    def known_unique_amenities(cls, value: list[str]) -> list[str]:
        unknown: list[str] = [item for item in value if item not in AMENITIES]
        if unknown:
            raise ValueError(f"amenities must be from {', '.join(AMENITIES)}")
        if len(set(value)) != len(value):
            raise ValueError("amenities must not repeat")
        # Always answer in the fixed AMENITIES order.
        return [item for item in AMENITIES if item in value]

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


type BookingStatus = Literal["booked", "cancelled"]


class Booking(BookingIn):
    id: int
    reference: str
    status: BookingStatus = "booked"


class PublicBooking(BaseModel):
    """What a guest sees when looking a booking up by its reference."""

    reference: str
    guest_name: str
    room_number: str
    room_type: str
    checkin: date
    checkout: date
    nights: int
    total_price: int
    status: BookingStatus
    # Decided by the server, so the page does not depend on the browser's date.
    cancellable: bool


class Credentials(BaseModel):
    username: str
    password: str


type Role = Literal["admin", "receptionist"]


class UserIn(BaseModel):
    username: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9._-]+$")
    password: str = Field(min_length=8, max_length=64)
    role: Role


class User(UserIn):
    id: int
    active: bool = True


class UserOut(BaseModel):
    """Public view of a user: the password is never returned."""

    id: int
    username: str
    role: Role
    active: bool


class UserUpdate(BaseModel):
    role: Role | None = None
    active: bool | None = None
