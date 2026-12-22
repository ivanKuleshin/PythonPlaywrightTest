"""Typed values of the contact form."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ContactForm:
    """
    The values typed into the "Send a message" form; an empty topic is the placeholder
    """

    name: str
    email: str
    topic: str
    message: str
