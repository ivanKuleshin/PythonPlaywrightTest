"""In-memory data store and the business checks shared by several routes."""

from itertools import count
from threading import Lock

from fastapi import HTTPException, status

from hotel_app.models import Booking, BookingIn, Room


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

    def get_room_or_404(self, room_id: int) -> Room:
        if room_id not in self.rooms:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "room not found")
        return self.rooms[room_id]

    def ensure_unique_number(self, number: str, exclude_id: int | None = None) -> None:
        for room in self.rooms.values():
            if room.number == number and room.id != exclude_id:
                raise HTTPException(status.HTTP_409_CONFLICT, f"room {number} already exists")

    def ensure_room_has_no_bookings(self, room_id: int) -> None:
        if any(booking.room_id == room_id for booking in self.bookings.values()):
            raise HTTPException(status.HTTP_409_CONFLICT, "room has bookings")

    def ensure_dates_free(self, data: BookingIn) -> None:
        for existing in self.bookings.values():
            overlaps: bool = data.checkin < existing.checkout and existing.checkin < data.checkout
            if existing.room_id == data.room_id and overlaps:
                raise HTTPException(
                    status.HTTP_409_CONFLICT, "room is already booked for these dates"
                )


# The single shared instance; every router imports this object.
store: Store = Store()
