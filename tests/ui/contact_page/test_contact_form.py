"""UI tests for the "Send a message" form on the Contact page."""

from dataclasses import replace

import pytest
from playwright.sync_api import Page, expect

from api.steps.contact_steps_api import ContactStepsApi
from assertions.contact_page_assertions import ContactPageAssertions
from data_builders.contact_builder import ContactBuilder
from data_builders.contact_constants import (
    EMAIL_INVALID,
    MESSAGE_TOO_SHORT,
    NAME_REQUIRED,
    PLACEHOLDER_TOPIC,
    THANK_YOU,
    TOPIC_REQUIRED,
)
from pages.models.contact_form_model import ContactForm
from pages.public.contact_page import ContactPage


@pytest.fixture
def contact_page(page: Page) -> ContactPage:
    """
    Open the contact page
    """

    contact_page: ContactPage = ContactPage(page)
    contact_page.open()
    expect(contact_page.send_button).to_be_enabled()
    return contact_page


@pytest.mark.smoke
def test_valid_message_is_sent_and_form_is_reset(
    contact_page: ContactPage, contact_steps_api: ContactStepsApi
) -> None:
    """
    Test that a valid message shows the thank-you text and clears the form
    """

    # Given
    form: ContactForm = ContactBuilder().build_form()
    contact_steps_api.track_message(form.name)

    # When
    contact_page.send_message(form)

    # Then
    expect(contact_page.error).to_be_empty()

    contact_checks: ContactPageAssertions = ContactPageAssertions(contact_page)
    contact_checks.has_thank_you(form, THANK_YOU)
    contact_checks.has_empty_form()


@pytest.mark.regression
def test_empty_form_shows_an_error_under_every_field_and_sends_nothing(
    contact_page: ContactPage,
) -> None:
    """
    Test that sending an empty form shows the four inline errors and no thank-you
    """

    # Given
    requests: list[str] = []
    contact_page.page.on("request", lambda request: requests.append(request.method))
    requests.clear()
    empty: ContactForm = ContactForm(name="", email="", topic=PLACEHOLDER_TOPIC, message="")

    # When
    contact_page.send_message(empty)

    # Then
    expect(contact_page.status).to_be_empty()

    contact_checks: ContactPageAssertions = ContactPageAssertions(contact_page)
    contact_checks.has_field_error("name", NAME_REQUIRED)
    contact_checks.has_field_error("email", EMAIL_INVALID)
    contact_checks.has_field_error("topic", TOPIC_REQUIRED)
    contact_checks.has_field_error("message", MESSAGE_TOO_SHORT)
    assert "POST" not in requests


@pytest.mark.regression
@pytest.mark.parametrize(
    ("changes", "field_id", "error"),
    [
        pytest.param({"name": " "}, "name", NAME_REQUIRED, id="name-only-spaces"),
        pytest.param({"name": "A"}, "name", NAME_REQUIRED, id="name-too-short"),
        pytest.param({"email": "guest.example.com"}, "email", EMAIL_INVALID, id="email-no-at"),
        pytest.param({"email": "guest@example"}, "email", EMAIL_INVALID, id="email-no-dot"),
        pytest.param({"topic": PLACEHOLDER_TOPIC}, "topic", TOPIC_REQUIRED, id="topic-missing"),
        pytest.param({"message": "too short"}, "message", MESSAGE_TOO_SHORT, id="message-short"),
        pytest.param(
            {"message": "   short   "}, "message", MESSAGE_TOO_SHORT, id="message-trimmed"
        ),
    ],
)
def test_invalid_value_shows_only_its_own_error(
    contact_page: ContactPage,
    changes: dict[str, str],
    field_id: str,
    error: str,
) -> None:
    """
    Test that one invalid value shows the error under its field only and sends nothing
    """

    # Given
    form: ContactForm = replace(ContactBuilder().build_form(), **changes)

    # When
    contact_page.send_message(form)

    # Then
    expect(contact_page.status).to_be_empty()

    contact_checks: ContactPageAssertions = ContactPageAssertions(contact_page)
    contact_checks.has_field_error(field_id, error)
    for other in {"name", "email", "topic", "message"} - {field_id}:
        expect(contact_page.get_field_error(other)).to_be_empty()
