"""Builder of valid contact forms for the UI."""

from typing import Self
from uuid import uuid4

from data_builders.ui.base_ui_builder import BaseUiBuilder
from pages.models.contact_form_model import ContactForm

_NAME_PREFIX: str = "Guest-"
_DEFAULT_TOPIC: str = "Booking"
_DEFAULT_MESSAGE: str = "Do you have a free room next week?"


class ContactBuilderUi(BaseUiBuilder[ContactForm]):
    """
    Build a valid contact form with a unique name
    """

    def __init__(self) -> None:
        self._name: str = _NAME_PREFIX + uuid4().hex[:8]
        self._email: str = f"{self._name.lower()}@example.com"
        self._topic: str = _DEFAULT_TOPIC
        self._message: str = _DEFAULT_MESSAGE

    def with_name(self, name: str) -> Self:
        self._name = name
        return self

    def with_email(self, email: str) -> Self:
        self._email = email
        return self

    def with_topic(self, topic: str) -> Self:
        self._topic = topic
        return self

    def with_message(self, message: str) -> Self:
        self._message = message
        return self

    def build(self) -> ContactForm:
        """
        Return the form values for the UI
        """

        return ContactForm(
            name=self._name, email=self._email, topic=self._topic, message=self._message
        )
