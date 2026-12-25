"""Builder of valid bookings for the API."""

from datetime import date, timedelta
from typing import Self
from uuid import uuid4

from api.models.requests.create_booking_request import CreateBookingRequest
from pages.models.booking_form_model import BookingForm

# hotel_app/README.md: a guest can cancel when check-in is at least this many days after today
FREE_CANCELLATION_DAYS: int = 2

_GUEST_NAME_PREFIX: str = "Guest-"

# far in the future, so a booking cannot clash with other tests
_DEFAULT_CHECKIN: str = "2030-01-10"
_DEFAULT_CHECKOUT: str = "2030-01-12"


class BookingBuilder:
    """
    Build a valid booking of a room, with a unique guest name
    """

    def __init__(self, room_id: int) -> None:
        self._room_id: int = room_id
        self._guest_name: str = _GUEST_NAME_PREFIX + uuid4().hex[:8]
        self._checkin: str = _DEFAULT_CHECKIN
        self._checkout: str = _DEFAULT_CHECKOUT

    def with_guest_name(self, guest_name: str) -> Self:
        self._guest_name = guest_name
        return self

    def with_dates(self, checkin: str, checkout: str) -> Self:
        self._checkin = checkin
        self._checkout = checkout
        return self

    def with_checkin_in(self, days: int) -> Self:
        """
        One night starting this many days after today
        """

        checkin: date = date.today() + timedelta(days=days)
        return self.with_dates(checkin.isoformat(), (checkin + timedelta(days=1)).isoformat())

    def build(self) -> CreateBookingRequest:
        """
        Return the booking as the body of POST /api/bookings
        """

        return CreateBookingRequest(
            room_id=self._room_id,
            guest_name=self._guest_name,
            checkin=self._checkin,
            checkout=self._checkout,
        )

    def build_form(self, room_label: str) -> BookingForm:
        """
        Return the UI form values; room_label is the option text "Room <number> (<type>)"
        """

        return BookingForm(
            room=room_label,
            guest=self._guest_name,
            checkin=self._checkin,
            checkout=self._checkout,
        )
