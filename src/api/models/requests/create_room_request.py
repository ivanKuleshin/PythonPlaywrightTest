"""Request model of POST /api/rooms."""

from pydantic import BaseModel


class CreateRoomRequest(BaseModel):
    """Body of POST /api/rooms"""

    number: str
    type: str
    price: int
    accessible: bool = False
    description: str = ""
    max_guests: int = 2
    amenities: list[str] = []
    available_from: str | None = None
    available_to: str | None = None
