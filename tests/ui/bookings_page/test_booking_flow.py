"""UI tests for the public booking flow: room page, booking form, confirmation page."""

from collections.abc import Callable
from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, expect

from api.constants.known_issues import NO_PENDING_STATE, SILENT_FAILURE
from api.mocks.clients.booking_mock_client import BookingMockClient
from api.mocks.held_route_mock import HeldRouteMock
from api.mocks.route_mock import RouteMock
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from api.steps.booking_steps_api import BookingStepsApi
from assertions.common_assertions import assert_disabled_while_sending, assert_error_shown
from config import settings
from constants.booking_constants import FREE_CANCELLATION_DAYS
from data_builders.api.booking_builder_api import BookingBuilderApi
from pages.public.booking_confirmation_page import BookingConfirmationPage
from pages.public.room_details_page import RoomDetailsPage

_CHECKIN: str = "2030-01-10"
_CHECKOUT: str = "2030-01-12"
_NIGHTS: str = "2"
_ERROR_OVERLAP: str = "room is already booked for these dates"
_ROOM_NOT_FOUND: str = "Room not found"
_CONFIRM_CANCEL: str = "Cancel booking {reference}?"
_HEADING_CANCELLED: str = "Booking cancelled"
_MESSAGE_CANCELLED: str = "Your booking was cancelled"
_ERROR_CANCEL: str = "Could not cancel the booking"
_HEADING_CONFIRMED: str = "Booking confirmed"
_CANCEL_FAILURES: list = [
    pytest.param(lambda mock, reference: mock.block_cancel(reference), id="request-blocked"),
    pytest.param(lambda mock, reference: mock.fail_cancel(reference), id="server-error-500"),
]


@pytest.mark.smoke
def test_guest_books_a_room_and_sees_the_confirmation(
    page: Page,
    api_room: RoomResponse,
) -> None:
    """
    Test that a guest who books a room is sent to a confirmation with the booking
    details
    """

    # Given
    guest: str = BookingBuilderApi(api_room.id).build().guest_name
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room(api_room.number, f"checkin={_CHECKIN}&checkout={_CHECKOUT}")

    # When
    details_page.guest_input.fill(guest)
    details_page.book_button.click()

    # Then
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    expect(confirmation_page.heading).to_have_text("Booking confirmed")
    expect(confirmation_page.reference).not_to_be_empty()
    expect(confirmation_page.guest).to_have_text(guest)
    expect(confirmation_page.room).to_contain_text(api_room.number)
    expect(confirmation_page.checkin).to_have_text(_CHECKIN)
    expect(confirmation_page.checkout).to_have_text(_CHECKOUT)
    expect(confirmation_page.nights).to_have_text(_NIGHTS)


@pytest.mark.regression
def test_room_page_prefills_the_dates_from_the_address(
    page: Page,
    api_room: RoomResponse,
) -> None:
    """
    Test that the dates in the address are prefilled in the booking form
    """

    # When
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room(api_room.number, f"checkin={_CHECKIN}&checkout={_CHECKOUT}")

    # Then
    expect(details_page.checkin_input).to_have_value(_CHECKIN)
    expect(details_page.checkout_input).to_have_value(_CHECKOUT)


@pytest.mark.regression
@pytest.mark.usefixtures("api_booking")
def test_booking_overlapping_dates_shows_an_error(
    page: Page,
    api_room: RoomResponse,
) -> None:
    """
    Test that booking dates that overlap an existing booking shows an error and stays
    on the page
    """

    # Given
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room(api_room.number, f"checkin={_CHECKIN}&checkout={_CHECKOUT}")

    # When
    details_page.guest_input.fill("Overlap Guest")
    details_page.book_button.click()

    # Then
    expect(details_page.error).to_have_text(_ERROR_OVERLAP)
    expected_url: str = urljoin(
        settings.base_url,
        f"{details_page.PATH}/{api_room.number}?checkin={_CHECKIN}&checkout={_CHECKOUT}",
    )
    expect(page).to_have_url(expected_url)


@pytest.mark.regression
def test_unknown_room_number_shows_room_not_found(page: Page) -> None:
    """
    Test that a room number that does not exist shows "Room not found" and no booking
    form
    """

    # When
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room("NO-SUCH-RM")

    # Then
    expect(details_page.heading).to_have_text(_ROOM_NOT_FOUND)
    expect(details_page.book_button).to_have_count(0)


@pytest.mark.regression
def test_copy_reference_confirms_the_copy(
    page: Page,
    api_booking: BookingResponse,
) -> None:
    """
    Test that "Copy reference" copies the reference and shows "Copied!"
    """

    # Given
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    confirmation_page.stub_clipboard()
    confirmation_page.open_booking(api_booking.reference)
    expect(confirmation_page.reference).to_have_text(api_booking.reference)

    # When
    confirmation_page.copy_button.click()

    # Then
    expect(confirmation_page.status).to_have_text("Copied!")
    assert confirmation_page.get_copied_text() == api_booking.reference


@pytest.mark.regression
def test_unknown_booking_reference_shows_booking_not_found(page: Page) -> None:
    """
    Test that a reference that does not exist shows "Booking not found"
    """

    # When
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    confirmation_page.open_booking("NO-SUCH-REF")

    # Then
    expect(confirmation_page.heading).to_have_text("Booking not found")


@pytest.mark.smoke
def test_guest_cancels_a_booking(page: Page, api_booking: BookingResponse) -> None:
    """
    Test that a guest can cancel a booking and it stays cancelled after a reload
    """

    # Given
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    confirmation_page.open_booking(api_booking.reference)

    # When
    question: str = confirmation_page.cancel_booking()

    # Then
    assert question == _CONFIRM_CANCEL.format(reference=api_booking.reference)
    expect(confirmation_page.status).to_have_text(_MESSAGE_CANCELLED)
    expect(confirmation_page.heading).to_have_text(_HEADING_CANCELLED)
    expect(confirmation_page.cancel_button).to_be_hidden()

    confirmation_page.reload()
    expect(confirmation_page.heading).to_have_text(_HEADING_CANCELLED)
    expect(confirmation_page.reference).to_have_text(api_booking.reference)
    expect(confirmation_page.cancel_button).to_be_hidden()
    expect(confirmation_page.cancellation_ended).to_be_hidden()


@pytest.mark.regression
def test_dismissing_the_confirm_keeps_the_guest_booking(
    page: Page,
    api_booking: BookingResponse,
) -> None:
    """
    Test that dismissing the confirmation leaves the booking as it was
    """

    # Given
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    confirmation_page.open_booking(api_booking.reference)

    # When
    confirmation_page.cancel_booking(accept=False)

    # Then
    expect(confirmation_page.status).to_be_empty()
    confirmation_page.reload()
    expect(confirmation_page.heading).to_have_text("Booking confirmed")
    expect(confirmation_page.cancel_button).to_be_visible()


@pytest.mark.regression
@pytest.mark.parametrize(
    "days_before_checkin, can_cancel",
    [
        pytest.param(FREE_CANCELLATION_DAYS, True, id="last-day"),
        pytest.param(FREE_CANCELLATION_DAYS - 1, False, id="too-late"),
    ],
)
def test_cancellation_ends_two_days_before_checkin(
    page: Page,
    api_room: RoomResponse,
    booking_steps_api: BookingStepsApi,
    days_before_checkin: int,
    can_cancel: bool,
) -> None:
    """
    Test that "Cancel booking" is offered only until two days before check-in
    """

    # Given
    booking: BookingResponse = booking_steps_api.create_booking(
        api_room.id,
        BookingBuilderApi(api_room.id).with_checkin_in(days_before_checkin).build(),
    )

    # When
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    confirmation_page.open_booking(booking.reference)

    # Then
    expect(confirmation_page.reference).to_have_text(booking.reference)
    expect(confirmation_page.cancel_button).to_be_visible(visible=can_cancel)
    expect(confirmation_page.cancellation_ended).to_be_visible(visible=not can_cancel)


@pytest.mark.regression
def test_cancelled_dates_can_be_booked_again(
    page: Page,
    api_room: RoomResponse,
    api_booking: BookingResponse,
    booking_steps_api: BookingStepsApi,
) -> None:
    """
    Test that the dates of a cancelled booking are free for another guest
    """

    # Given
    booking_steps_api.cancel_booking(api_booking.reference)
    guest: str = BookingBuilderApi(api_room.id).build().guest_name
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room(api_room.number)

    # When
    details_page.book(guest, api_booking.checkin, api_booking.checkout)

    # Then
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    expect(confirmation_page.heading).to_have_text("Booking confirmed")
    expect(confirmation_page.guest).to_have_text(guest)


@pytest.mark.regression
def test_cancel_button_is_disabled_while_cancelling(
    page: Page, api_booking: BookingResponse, booking_mock: BookingMockClient
) -> None:
    """
    Test that "Cancel booking" is disabled until the cancellation is answered
    """

    # Given
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    confirmation_page.open_booking(api_booking.reference)
    cancel: HeldRouteMock = booking_mock.hold_cancel(api_booking.reference)

    # When
    with cancel.expect_request():
        confirmation_page.cancel_booking()

    # Then
    expect(confirmation_page.cancel_button).to_be_disabled()
    assert cancel.count == 1


@pytest.mark.regression
def test_answered_cancellation_shows_booking_cancelled(
    page: Page, api_booking: BookingResponse, booking_mock: BookingMockClient
) -> None:
    """
    Test that the page shows "Booking cancelled" after the slow answer, with one request sent
    """

    # Given
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    confirmation_page.open_booking(api_booking.reference)
    cancel: HeldRouteMock = booking_mock.hold_cancel(api_booking.reference)
    with cancel.expect_request():
        confirmation_page.cancel_booking()

    # When
    cancel.release()

    # Then
    expect(confirmation_page.heading).to_have_text(_HEADING_CANCELLED)
    assert cancel.count == 1


@pytest.mark.regression
@pytest.mark.parametrize("make_failure", _CANCEL_FAILURES)
def test_failed_cancellation_shows_an_error(
    page: Page,
    api_booking: BookingResponse,
    booking_mock: BookingMockClient,
    make_failure: Callable[[BookingMockClient, str], RouteMock],
) -> None:
    """
    Test that a failed cancellation shows an error and leaves the booking confirmed
    """

    # Given
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    confirmation_page.open_booking(api_booking.reference)
    cancel: RouteMock = make_failure(booking_mock, api_booking.reference)

    # When
    with cancel.expect_request():
        confirmation_page.cancel_booking()

    # Then
    expect(confirmation_page.error).to_have_text(_ERROR_CANCEL)
    expect(confirmation_page.heading).to_have_text(_HEADING_CONFIRMED)
    expect(confirmation_page.cancel_button).to_be_enabled()


@pytest.mark.regression
@pytest.mark.parametrize("make_failure", _CANCEL_FAILURES)
def test_failed_cancellation_can_be_retried(
    page: Page,
    api_booking: BookingResponse,
    booking_mock: BookingMockClient,
    make_failure: Callable[[BookingMockClient, str], RouteMock],
) -> None:
    """
    Test that a second try after a failed cancellation cancels the booking
    """

    # Given
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    confirmation_page.open_booking(api_booking.reference)
    cancel: RouteMock = make_failure(booking_mock, api_booking.reference)
    with cancel.expect_request():
        confirmation_page.cancel_booking()
    expect(confirmation_page.error).to_have_text(_ERROR_CANCEL)
    cancel.remove()

    # When
    confirmation_page.cancel_booking()

    # Then
    expect(confirmation_page.heading).to_have_text(_HEADING_CANCELLED)
    expect(confirmation_page.error).to_be_empty()


@pytest.mark.regression
@SILENT_FAILURE
def test_failed_guest_booking_shows_an_error(
    page: Page, api_room: RoomResponse, booking_mock: BookingMockClient
) -> None:
    """
    Test that a booking request that cannot reach the server is reported to the guest
    """

    # Given
    guest: str = BookingBuilderApi(api_room.id).build().guest_name
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room(api_room.number)
    details_page.fill_booking(guest, _CHECKIN, _CHECKOUT)
    create: RouteMock = booking_mock.block_create()

    # When
    with create.expect_failure():
        details_page.book_button.click()

    # Then
    expect(details_page.guest_input).to_have_value(guest)
    expect(details_page.book_button).to_be_enabled()

    assert_error_shown(details_page.error)


@pytest.mark.regression
@NO_PENDING_STATE
def test_double_click_on_book_now_sends_one_booking(
    page: Page, api_room: RoomResponse, booking_mock: BookingMockClient
) -> None:
    """
    Test that "Book now" is disabled while booking, so a double click sends one request
    """

    # Given
    guest: str = BookingBuilderApi(api_room.id).build().guest_name
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room(api_room.number)
    details_page.fill_booking(guest, _CHECKIN, _CHECKOUT)
    create: HeldRouteMock = booking_mock.hold_create()

    # When
    with create.expect_request():
        details_page.book_button.dblclick()

    # Then
    assert_disabled_while_sending(details_page.book_button)
    assert create.count == 1
