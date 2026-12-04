"""Request and response models; Pydantic validation turns invalid data into 422."""

from datetime import date
from typing import Self

from pydantic import BaseModel, Field, field_validator, model_validator

from hotel_app.config import ROOM_TYPES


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
