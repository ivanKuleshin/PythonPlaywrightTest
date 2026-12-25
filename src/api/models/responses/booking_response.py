"""Response model of the bookings endpoints."""

from pydantic import BaseModel


class BookingResponse(BaseModel):
    """A booking as the API returns it"""

    id: int
    reference: str
    room_id: int
    guest_name: str
    checkin: str
    checkout: str
    status: str
