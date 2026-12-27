"""Response model of the rooms endpoints."""

from pydantic import BaseModel


class RoomResponse(BaseModel):
    """A room as the API returns it"""

    id: int
    number: str
    type: str
    price: int
    accessible: bool
    description: str
    max_guests: int
    amenities: list[str]
    available_from: str | None
    available_to: str | None
