"""UI tests for the staff bookings page."""

import pytest
from playwright.sync_api import expect

from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from api.steps.booking_steps import BookingSteps
from api.steps.room_steps import RoomSteps
from data_builders.booking_builder import BookingBuilder
from pages.components.edit_booking_dialog import EditBookingDialog
from pages.models.booking_form_model import BookingForm
from pages.private.bookings_page import BookingsPage

_ROOM_LABEL: str = "Room {number} ({type})"
_MESSAGE_ADDED: str = "Booking for {guest} added"
_MESSAGE_UPDATED: str = "Booking for {guest} updated"
_MESSAGE_CANCELLED: str = "Booking for {guest} cancelled"
_CONFIRM_CANCEL: str = "Cancel booking for {guest}?"
_ERROR_OVERLAP: str = "room is already booked for these dates"
# the default dates of BookingBuilder: two nights
_NIGHTS: str = "2"
_ACTIONS: str = "EditCancel booking"


@pytest.mark.smoke
def test_added_booking_shows_in_the_table(
    api_room: RoomResponse, admin_bookings_page: BookingsPage
) -> None:
    """
    Test that a booking added through the form shows its guest, room, dates and nights
    """

    # Given
    booking: BookingForm = BookingBuilder(api_room.id).build_form(_room_label(api_room))

    # When
    admin_bookings_page.add_booking(booking)

    # Then
    expect(admin_bookings_page.error).to_be_empty()
    expect(admin_bookings_page.status).to_have_text(_MESSAGE_ADDED.format(guest=booking.guest))
    expect(admin_bookings_page.get_row_cells(booking.guest)).to_have_text(
        [
            booking.guest,
            api_room.number,
            booking.checkin,
            booking.checkout,
            _NIGHTS,
            "Booked",
            _ACTIONS,
        ]
    )


@pytest.mark.regression
def test_overlapping_booking_is_rejected(
    api_booking: BookingResponse, api_room: RoomResponse, admin_bookings_page: BookingsPage
) -> None:
    """
    Test that a booking whose dates overlap an existing booking of the room is rejected
    """

    # Given
    overlapping: BookingForm = BookingBuilder(api_room.id).build_form(_room_label(api_room))

    # When
    admin_bookings_page.add_booking(overlapping)

    # Then
    expect(admin_bookings_page.error).to_have_text(_ERROR_OVERLAP)
    expect(admin_bookings_page.status).to_be_empty()
    expect(admin_bookings_page.get_row(overlapping.guest)).to_have_count(0)
    expect(admin_bookings_page.get_row(api_booking.guest_name)).to_have_count(1)


@pytest.mark.regression
def test_cancelled_booking_leaves_the_table(
    api_booking: BookingResponse, admin_bookings_page: BookingsPage
) -> None:
    """
    Test that accepting the confirmation cancels the booking and removes its row
    """

    # When
    confirmation: str = admin_bookings_page.cancel_booking(api_booking.guest_name)

    # Then
    assert confirmation == _CONFIRM_CANCEL.format(guest=api_booking.guest_name)
    expect(admin_bookings_page.status).to_have_text(
        _MESSAGE_CANCELLED.format(guest=api_booking.guest_name)
    )
    expect(admin_bookings_page.get_row(api_booking.guest_name)).to_have_count(0)


@pytest.mark.regression
def test_guest_cancelled_booking_can_only_be_deleted(
    api_booking: BookingResponse, booking_steps: BookingSteps, admin_bookings_page: BookingsPage
) -> None:
    """
    Test that a booking cancelled by its guest shows "Cancelled" and staff can delete it
    """

    # Given
    booking_steps.cancel_booking(api_booking.reference)
    admin_bookings_page.reload()
    expect(admin_bookings_page.get_row_cells(api_booking.guest_name).nth(5)).to_have_text(
        "Cancelled"
    )
    expect(admin_bookings_page.get_row_cells(api_booking.guest_name).nth(6)).to_have_text("Delete")

    # When
    confirmation: str = admin_bookings_page.delete_booking(api_booking.guest_name)

    # Then
    assert confirmation == f"Delete booking for {api_booking.guest_name}?"
    expect(admin_bookings_page.status).to_have_text(f"Booking for {api_booking.guest_name} deleted")
    expect(admin_bookings_page.get_row(api_booking.guest_name)).to_have_count(0)


@pytest.mark.regression
def test_dismissing_cancel_keeps_the_booking(
    api_booking: BookingResponse, admin_bookings_page: BookingsPage
) -> None:
    """
    Test that dismissing the confirmation keeps the booking and shows no message
    """

    # When
    admin_bookings_page.cancel_booking(api_booking.guest_name, accept=False)

    # Then
    expect(admin_bookings_page.get_row(api_booking.guest_name)).to_have_count(1)
    expect(admin_bookings_page.status).to_be_empty()
    expect(admin_bookings_page.error).to_be_empty()


@pytest.mark.regression
def test_edited_booking_is_saved(
    api_booking: BookingResponse, admin_bookings_page: BookingsPage
) -> None:
    """
    Test that renaming a guest in the Edit dialog saves the booking and updates its row
    """

    # Given
    new_guest: str = api_booking.guest_name + "-new"
    admin_bookings_page.open_editor(api_booking.guest_name)
    dialog: EditBookingDialog = admin_bookings_page.edit_dialog

    # When
    dialog.guest_input.fill(new_guest)
    dialog.save()

    # Then
    expect(dialog.root).to_have_count(0)
    expect(admin_bookings_page.status).to_have_text(_MESSAGE_UPDATED.format(guest=new_guest))
    expect(admin_bookings_page.get_row(new_guest)).to_have_count(1)
    expect(admin_bookings_page.get_row(api_booking.guest_name)).to_have_count(0)


@pytest.mark.regression
@pytest.mark.parametrize(
    "use_escape",
    [
        pytest.param(False, id="cancel"),
        pytest.param(True, id="escape"),
    ],
)
def test_discarded_booking_edit_is_not_saved(
    api_booking: BookingResponse, admin_bookings_page: BookingsPage, use_escape: bool
) -> None:
    """
    Test that closing the Edit dialog with Cancel or Escape keeps the booking unchanged
    """

    # Given
    admin_bookings_page.open_editor(api_booking.guest_name)
    dialog: EditBookingDialog = admin_bookings_page.edit_dialog
    dialog.guest_input.fill(api_booking.guest_name + "-new")

    # When
    if use_escape:
        dialog.guest_input.press("Escape")
    else:
        dialog.cancel()

    # Then
    expect(dialog.root).to_have_count(0)
    expect(admin_bookings_page.status).to_be_empty()
    expect(admin_bookings_page.get_row(api_booking.guest_name)).to_have_count(1)


@pytest.mark.regression
def test_room_filter_shows_only_the_bookings_of_that_room(
    api_booking: BookingResponse,
    api_room: RoomResponse,
    room_steps: RoomSteps,
    booking_steps: BookingSteps,
    admin_bookings_page: BookingsPage,
) -> None:
    """
    Test that "Filter by room" keeps only the bookings of the chosen room
    """

    # Given
    other_room: RoomResponse = room_steps.create_room()
    other_booking: BookingResponse = booking_steps.create_booking(other_room.id)
    admin_bookings_page.reload()
    expect(admin_bookings_page.get_row(other_booking.guest_name)).to_have_count(1)

    # When
    admin_bookings_page.filter_by_room(_room_label(api_room))

    # Then
    expect(admin_bookings_page.get_row(other_booking.guest_name)).to_have_count(0)
    expect(admin_bookings_page.get_row(api_booking.guest_name)).to_have_count(1)


@pytest.mark.regression
def test_changing_the_room_filter_shows_the_other_rooms_bookings(
    api_booking: BookingResponse,
    api_room: RoomResponse,
    room_steps: RoomSteps,
    booking_steps: BookingSteps,
    admin_bookings_page: BookingsPage,
) -> None:
    """
    Test that choosing another room in "Filter by room" replaces the shown bookings
    """

    # Given
    other_room: RoomResponse = room_steps.create_room()
    other_booking: BookingResponse = booking_steps.create_booking(other_room.id)
    admin_bookings_page.reload()
    expect(admin_bookings_page.get_row(other_booking.guest_name)).to_have_count(1)
    admin_bookings_page.filter_by_room(_room_label(api_room))
    expect(admin_bookings_page.get_row(other_booking.guest_name)).to_have_count(0)

    # When
    admin_bookings_page.filter_by_room(_room_label(other_room))

    # Then
    expect(admin_bookings_page.get_row(api_booking.guest_name)).to_have_count(0)
    expect(admin_bookings_page.get_row(other_booking.guest_name)).to_have_count(1)


def _room_label(room: RoomResponse) -> str:
    return _ROOM_LABEL.format(number=room.number, type=room.type)
