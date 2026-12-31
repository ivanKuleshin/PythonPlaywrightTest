"""Typed values of the contact form."""

from dataclasses import dataclass

from pages.models.base_model import BaseUiModel


@dataclass(frozen=True)
class ContactForm(BaseUiModel):
    """
    The values typed into the "Send a message" form; an empty topic is the placeholder
    """

    name: str
    email: str
    topic: str
    message: str
