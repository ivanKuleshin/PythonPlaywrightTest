"""The values of the "Add booking" form, as typed on the bookings page."""

from dataclasses import dataclass

from pages.models.base_model import BaseUiModel


@dataclass(frozen=True)
class BookingForm(BaseUiModel):
    """
    One booking as typed in the form; the room is the option text "Room <number> (<type>)"
    """

    room: str
    guest: str
    checkin: str
    checkout: str
