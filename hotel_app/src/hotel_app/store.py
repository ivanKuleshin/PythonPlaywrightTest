"""In-memory data store and the business checks shared by several routes."""

import secrets
import string
from datetime import date, timedelta
from itertools import count
from threading import Lock

from fastapi import HTTPException, status

from hotel_app.config import ADMIN_PASSWORD, ADMIN_USER
from hotel_app.models import Booking, BookingIn, Room, User

# A guest can cancel until this many days before check-in.
FREE_CANCELLATION: timedelta = timedelta(days=2)


class Store:
    """In-memory data guarded by a lock, so parallel test workers cannot corrupt it."""

    def __init__(self) -> None:
        self.lock: Lock = Lock()
        self.rooms: dict[int, Room] = {}
        self.bookings: dict[int, Booking] = {}
        self.users: dict[int, User] = {}
        # token -> id of the user it belongs to
        self.tokens: dict[str, int] = {}
        self._user_ids = count(1)
        self._room_ids = count(1)
        self._booking_ids = count(1)

    def next_room_id(self) -> int:
        return next(self._room_ids)

    def next_booking_id(self) -> int:
        return next(self._booking_ids)

    def new_reference(self) -> str:
        """Call under the lock: returns an unused "HD-XXXXXX" booking reference."""

        alphabet: str = string.ascii_uppercase + string.digits
        while True:
            reference: str = "HD-" + "".join(secrets.choice(alphabet) for _ in range(6))
            if all(booking.reference != reference for booking in self.bookings.values()):
                return reference

    def next_user_id(self) -> int:
        return next(self._user_ids)

    def get_user_or_404(self, user_id: int) -> User:
        if user_id not in self.users:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "user not found")
        return self.users[user_id]

    def find_user(self, username: str) -> User | None:
        for user in self.users.values():
            if user.username == username:
                return user
        return None

    def ensure_unique_username(self, username: str) -> None:
        if self.find_user(username) is not None:
            raise HTTPException(status.HTTP_409_CONFLICT, f"user {username} already exists")

    def active_admin_count(self) -> int:
        return sum(1 for user in self.users.values() if user.role == "admin" and user.active)

    def ensure_last_admin_stays(self, user: User) -> None:
        """Call before a change that removes `user` from the active admins."""

        if user.role == "admin" and user.active and self.active_admin_count() <= 1:
            raise HTTPException(status.HTTP_409_CONFLICT, "at least one active admin is required")

    def revoke_tokens(self, user_id: int) -> None:
        for token in [t for t, owner in self.tokens.items() if owner == user_id]:
            del self.tokens[token]

    def get_room_or_404(self, room_id: int) -> Room:
        if room_id not in self.rooms:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "room not found")
        return self.rooms[room_id]

    def find_room_by_number(self, number: str) -> Room | None:
        for room in self.rooms.values():
            if room.number.lower() == number.lower():
                return room
        return None

    def ensure_unique_number(self, number: str, exclude_id: int | None = None) -> None:
        for room in self.rooms.values():
            if room.number.lower() == number.lower() and room.id != exclude_id:
                raise HTTPException(status.HTTP_409_CONFLICT, f"room {number} already exists")

    def ensure_room_has_no_bookings(self, room_id: int) -> None:
        if any(
            booking.room_id == room_id and booking.status == "booked"
            for booking in self.bookings.values()
        ):
            raise HTTPException(status.HTTP_409_CONFLICT, "room has bookings")

    def delete_room_bookings(self, room_id: int) -> None:
        """Call under the lock, when the room itself is deleted."""

        for booking_id in [b.id for b in self.bookings.values() if b.room_id == room_id]:
            del self.bookings[booking_id]

    def can_cancel(self, booking: Booking) -> bool:
        """Whether a guest can still cancel this booking."""

        return booking.status == "booked" and booking.checkin - date.today() >= FREE_CANCELLATION

    def ensure_checkin_not_past(self, checkin: date) -> None:
        # "Today" is the server's local date.
        if checkin < date.today():
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_CONTENT, "checkin must not be in the past"
            )

    def is_within_window(self, room: Room, checkin: date, checkout: date) -> bool:
        """Whether the stay fits the room's Available from / Available to dates."""

        starts_in_time: bool = room.available_from is None or checkin >= room.available_from
        ends_in_time: bool = room.available_to is None or checkout <= room.available_to
        return starts_in_time and ends_in_time

    def ensure_within_window(self, data: BookingIn) -> None:
        room: Room = self.get_room_or_404(data.room_id)
        if not self.is_within_window(room, data.checkin, data.checkout):
            raise HTTPException(status.HTTP_409_CONFLICT, "room is not available for these dates")

    def ensure_dates_free(self, data: BookingIn, exclude_id: int | None = None) -> None:
        for existing in self.bookings.values():
            if existing.status == "cancelled":
                continue
            overlaps: bool = data.checkin < existing.checkout and existing.checkin < data.checkout
            same_room: bool = existing.room_id == data.room_id
            if same_room and existing.id != exclude_id and overlaps:
                raise HTTPException(
                    status.HTTP_409_CONFLICT, "room is already booked for these dates"
                )


# The single shared instance; every router imports this object.
store: Store = Store()

# The admin from the environment is user 1.
_admin: User = User(
    id=store.next_user_id(), username=ADMIN_USER, password=ADMIN_PASSWORD, role="admin"
)
store.users[_admin.id] = _admin
