"""UI tests for the "Send a message" form on the Contact page."""

from dataclasses import replace

import pytest
from playwright.sync_api import APIRequestContext, expect

from api.clients.contact_client import ContactClient
from api.mocks.clients.contact_mock_client import ContactMockClient
from api.mocks.held_route_mock import HeldRouteMock
from api.models.responses.contact_message_response import ContactMessageResponse
from api.steps.contact_steps_api import ContactStepsApi
from assertions.contact_page_assertions import ContactPageAssertions
from constants.contact_constants import (
    EMAIL_INVALID,
    MESSAGE_TOO_SHORT,
    NAME_REQUIRED,
    PLACEHOLDER_TOPIC,
    THANK_YOU,
    TOPIC_REQUIRED,
)
from data_builders.ui.contact_builder_ui import ContactBuilderUi
from pages.models.contact_form_model import ContactForm
from pages.public.contact_page import ContactPage


@pytest.mark.smoke
def test_valid_message_is_sent_and_form_is_reset(
    contact_page: ContactPage, contact_steps_api: ContactStepsApi
) -> None:
    """
    Test that a valid message shows the thank-you text and clears the form
    """

    # Given
    form: ContactForm = ContactBuilderUi().build()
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
    form: ContactForm = replace(ContactBuilderUi().build(), **changes)

    # When
    contact_page.send_message(form)

    # Then
    expect(contact_page.status).to_be_empty()

    contact_checks: ContactPageAssertions = ContactPageAssertions(contact_page)
    contact_checks.has_field_error(field_id, error)
    for other in {"name", "email", "topic", "message"} - {field_id}:
        expect(contact_page.get_field_error(other)).to_be_empty()


@pytest.mark.regression
def test_double_click_on_send_message_sends_one_request(
    contact_page: ContactPage,
    contact_steps_api: ContactStepsApi,
    contact_mock: ContactMockClient,
) -> None:
    """
    Test that "Send message" is disabled while sending, so a double click sends one request
    """

    # Given
    form: ContactForm = ContactBuilderUi().build()
    contact_steps_api.track_message(form.name)
    contact_page.fill(form)
    send: HeldRouteMock = contact_mock.hold_send()

    # When
    with send.expect_request():
        contact_page.send_button.dblclick()

    # Then
    expect(contact_page.send_button).to_be_disabled()
    assert send.count == 1


@pytest.mark.regression
def test_double_clicked_message_is_stored_once(
    contact_page: ContactPage,
    contact_steps_api: ContactStepsApi,
    contact_mock: ContactMockClient,
    api_request: APIRequestContext,
    auth_token: str,
) -> None:
    """
    Test that a double-clicked message is stored once after the slow answer
    """

    # Given
    form: ContactForm = ContactBuilderUi().build()
    contact_steps_api.track_message(form.name)
    contact_page.fill(form)
    send: HeldRouteMock = contact_mock.hold_send()
    with send.expect_request():
        contact_page.send_button.dblclick()

    # When
    send.release()

    # Then
    ContactPageAssertions(contact_page).has_thank_you(form, THANK_YOU)
    # the thank-you text shows only after the server has stored the message
    messages: list[ContactMessageResponse] = ContactClient(api_request).get_contact_messages(
        auth_token
    )
    assert [message.name for message in messages].count(form.name) == 1
    assert send.count == 1
