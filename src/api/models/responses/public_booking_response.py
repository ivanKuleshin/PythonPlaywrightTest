"""Response model of the public booking endpoints."""

from pydantic import BaseModel


class PublicBookingResponse(BaseModel):
    """A booking as a guest sees it, looked up by reference"""

    reference: str
    guest_name: str
    room_number: str
    room_type: str
    checkin: str
    checkout: str
    nights: int
    total_price: int
    status: str
    cancellable: bool
