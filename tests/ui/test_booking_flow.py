"""UI tests for the public booking flow: room page, booking form, confirmation page."""

import pytest
from playwright.sync_api import Page, expect

from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from data_builders.booking_builder import BookingBuilder
from pages.public.booking_confirmation_page import BookingConfirmationPage
from pages.public.room_details_page import RoomDetailsPage

_CHECKIN: str = "2030-01-10"
_CHECKOUT: str = "2030-01-12"
_NIGHTS: str = "2"
_ERROR_OVERLAP: str = "room is already booked for these dates"
_ROOM_NOT_FOUND: str = "Room not found"


@pytest.mark.smoke
def test_guest_books_a_room_and_sees_the_confirmation(
    page: Page, room_bookings_cleanup: RoomResponse
) -> None:
    """
    Test that a guest who books a room is sent to a confirmation with the booking details
    """

    # Given
    room: RoomResponse = room_bookings_cleanup
    guest: str = BookingBuilder(room.id).build().guest_name
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room(room.number, f"checkin={_CHECKIN}&checkout={_CHECKOUT}")

    # When
    details_page.guest_input.fill(guest)
    details_page.book_button.click()

    # Then
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    expect(confirmation_page.heading).to_have_text("Booking confirmed")
    expect(confirmation_page.reference).not_to_be_empty()
    expect(confirmation_page.guest).to_have_text(guest)
    expect(confirmation_page.room).to_contain_text(room.number)
    expect(confirmation_page.checkin).to_have_text(_CHECKIN)
    expect(confirmation_page.checkout).to_have_text(_CHECKOUT)
    expect(confirmation_page.nights).to_have_text(_NIGHTS)


@pytest.mark.regression
def test_room_page_prefills_the_dates_from_the_address(
    page: Page, existing_room: RoomResponse
) -> None:
    """
    Test that the dates in the address are prefilled in the booking form
    """

    # When
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room(existing_room.number, f"checkin={_CHECKIN}&checkout={_CHECKOUT}")

    # Then
    expect(details_page.checkin_input).to_have_value(_CHECKIN)
    expect(details_page.checkout_input).to_have_value(_CHECKOUT)


@pytest.mark.regression
@pytest.mark.usefixtures("booked_room")
def test_booking_overlapping_dates_shows_an_error(
    page: Page, room_bookings_cleanup: RoomResponse
) -> None:
    """
    Test that booking dates that overlap an existing booking shows an error and stays on the page
    """

    # Given
    room: RoomResponse = room_bookings_cleanup
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room(room.number, f"checkin={_CHECKIN}&checkout={_CHECKOUT}")

    # When
    details_page.guest_input.fill("Overlap Guest")
    details_page.book_button.click()

    # Then
    expect(details_page.error).to_have_text(_ERROR_OVERLAP)
    expect(page).to_have_url(f"{page.url.split('?')[0]}?checkin={_CHECKIN}&checkout={_CHECKOUT}")


@pytest.mark.regression
def test_unknown_room_number_shows_room_not_found(page: Page) -> None:
    """
    Test that a room number that does not exist shows "Room not found" and no booking form
    """

    # When
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room("NO-SUCH-RM")

    # Then
    expect(details_page.heading).to_have_text(_ROOM_NOT_FOUND)
    expect(details_page.book_button).to_have_count(0)


@pytest.mark.regression
def test_copy_reference_confirms_the_copy(page: Page, booked_room: BookingResponse) -> None:
    """
    Test that "Copy reference" copies the reference and shows "Copied!"
    """

    # Given
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)
    confirmation_page.stub_clipboard()
    confirmation_page.open_booking(booked_room.reference)
    expect(confirmation_page.reference).to_have_text(booked_room.reference)

    # When
    confirmation_page.copy_button.click()

    # Then
    expect(confirmation_page.status).to_have_text("Copied!")
    assert confirmation_page.get_copied_text() == booked_room.reference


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
