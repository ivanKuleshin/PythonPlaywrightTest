"""Response model of the contact endpoints."""

from pydantic import BaseModel


class ContactMessageResponse(BaseModel):
    """A contact message as the API returns it"""

    id: int
    name: str
    email: str
    topic: str
    message: str
