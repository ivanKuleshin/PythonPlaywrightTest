"""Builder of valid bookings for the booking form."""

from datetime import date, timedelta
from typing import Self

from constants.booking_constants import DEFAULT_CHECKIN, DEFAULT_CHECKOUT
from data_builders.base.base_builder import unique_guest_name
from data_builders.ui.base_ui_builder import BaseUiBuilder
from pages.models.booking_form_model import BookingForm


class BookingBuilderUi(BaseUiBuilder[BookingForm]):
    """
    Build a booking as the values typed into the booking form
    """

    def __init__(self, room_label: str) -> None:
        """
        room_label is the option text "Room <number> (<type>)"
        """

        self._room_label: str = room_label
        self._guest_name: str = unique_guest_name()
        self._checkin: str = DEFAULT_CHECKIN
        self._checkout: str = DEFAULT_CHECKOUT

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

    def build(self) -> BookingForm:
        """
        Return the UI form values
        """

        return BookingForm(
            room=self._room_label,
            guest=self._guest_name,
            checkin=self._checkin,
            checkout=self._checkout,
        )
