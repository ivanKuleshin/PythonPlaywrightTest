"""The values of the "Add booking" form, as typed on the bookings page."""

from dataclasses import dataclass


@dataclass(frozen=True)
class BookingForm:
    """
    One booking as typed in the form; the room is the option text "Room <number> (<type>)"
    """

    room: str
    guest: str
    checkin: str
    checkout: str
