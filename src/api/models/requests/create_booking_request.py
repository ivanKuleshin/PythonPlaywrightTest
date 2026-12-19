"""Request model of POST /api/bookings."""

from pydantic import BaseModel


class CreateBookingRequest(BaseModel):
    """Body of POST /api/bookings; dates are ISO strings (YYYY-MM-DD)"""

    room_id: int
    guest_name: str
    checkin: str
    checkout: str
