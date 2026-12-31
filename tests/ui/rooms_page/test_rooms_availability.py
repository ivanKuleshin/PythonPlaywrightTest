"""UI tests for a room's Available from / Available to dates."""

import pytest
from playwright.sync_api import Page, expect

from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from api.steps.booking_steps_api import BookingStepsApi
from api.steps.room_steps_api import RoomStepsApi
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.room_form_assertions import RoomFormAssertions
from constants.room_constants import (
    MESSAGE_ROOM_ADDED,
    MESSAGE_ROOM_NOT_AVAILABLE,
    MESSAGE_ROOM_UPDATED,
)
from data_builders.api.booking_builder_api import BookingBuilderApi
from data_builders.api.room_builder_api import RoomBuilderApi
from data_builders.ui.booking_builder_ui import BookingBuilderUi
from data_builders.ui.room_builder_ui import RoomBuilderUi
from pages.components.edit_booking_dialog import EditBookingDialog
from pages.models.booking_form_model import BookingForm
from pages.models.room_form_model import RoomForm
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.bookings_page import BookingsPage
from pages.public.home_page import HomePage
from pages.public.room_details_page import RoomDetailsPage

_FROM: str = "2030-06-10"
_TO: str = "2030-06-20"


@pytest.fixture
def api_window_room(room_steps_api: RoomStepsApi) -> RoomResponse:
    """
    A room available only from _FROM to _TO
    """

    return room_steps_api.create_room(RoomBuilderApi().with_availability(_FROM, _TO).build())


@pytest.mark.smoke
def test_added_room_keeps_its_availability_dates(
    api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
) -> None:
    """
    Test that the dates entered for a new room are shown in its Edit dialog after a reload
    """

    # Given
    room: RoomForm = RoomBuilderUi().with_availability(_FROM, _TO).build()
    room_steps_api.track_room(room.number)
    api_admin_rooms_page.add_room(room)
    AdminRoomsPageAssertions(api_admin_rooms_page).has_status(
        MESSAGE_ROOM_ADDED.format(number=room.number)
    )

    # When
    api_admin_rooms_page.reload()
    api_admin_rooms_page.open_editor(room.number)

    # Then
    RoomFormAssertions(api_admin_rooms_page.edit_dialog).has_values(room)


@pytest.mark.regression
@pytest.mark.parametrize(
    ("available_from", "available_to", "checkin", "checkout", "is_free"),
    [
        pytest.param(_FROM, _TO, _FROM, _TO, True, id="whole-window"),
        pytest.param(_FROM, _TO, "2030-06-09", "2030-06-12", False, id="starts-too-early"),
        pytest.param(_FROM, _TO, "2030-06-18", "2030-06-21", False, id="ends-too-late"),
        pytest.param(_FROM, "", "2030-08-01", "2030-08-03", True, id="only-from-after"),
        pytest.param(_FROM, "", "2030-06-08", "2030-06-10", False, id="only-from-before"),
        pytest.param("", _TO, "2030-04-01", "2030-04-03", True, id="only-to-before"),
        pytest.param("", _TO, "2030-06-20", "2030-06-22", False, id="only-to-after"),
    ],
)
def test_public_search_and_room_filter_respect_the_availability_dates(
    api_admin_rooms_page: AdminRoomsPage,
    api_room: RoomResponse,
    room_steps_api: RoomStepsApi,
    available_from: str,
    available_to: str,
    checkin: str,
    checkout: str,
    is_free: bool,
) -> None:
    """
    Test that the home search and the rooms date filter list a room only for stays inside its dates
    """

    # Given
    room: RoomResponse = room_steps_api.create_room(
        RoomBuilderApi().with_availability(available_from, available_to).build()
    )
    home_page: HomePage = HomePage(api_admin_rooms_page.page)
    home_page.open()

    # When
    home_page.search_dates(checkin, checkout)

    # Then
    # the room without dates is always listed, so its card shows that the results are drawn
    expect(home_page.get_room_card(api_room.number)).to_have_count(1)
    expect(home_page.get_room_card(room.number)).to_have_count(int(is_free))

    api_admin_rooms_page.open()
    expect(api_admin_rooms_page.get_row(room.number)).to_have_count(1)
    api_admin_rooms_page.filter_by_dates(checkin, checkout)
    expect(api_admin_rooms_page.get_row(api_room.number)).to_have_count(1)
    expect(api_admin_rooms_page.get_row(room.number)).to_have_count(int(is_free))


@pytest.mark.regression
def test_clearing_the_dates_makes_the_room_always_available(
    api_window_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that emptying both dates in the Edit dialog removes the limit
    """

    # Given
    api_admin_rooms_page.filter_by_dates("2030-07-01", "2030-07-03")
    expect(api_admin_rooms_page.get_row(api_window_room.number)).to_have_count(0)
    api_admin_rooms_page.show_all_rooms()
    changed: RoomForm = RoomBuilderUi.from_room(api_window_room).with_availability().build()

    # When
    api_admin_rooms_page.edit_room(api_window_room.number, changed)
    AdminRoomsPageAssertions(api_admin_rooms_page).has_status(
        MESSAGE_ROOM_UPDATED.format(number=api_window_room.number)
    )
    api_admin_rooms_page.filter_by_dates("2030-07-01", "2030-07-03")

    # Then
    expect(api_admin_rooms_page.get_row(api_window_room.number)).to_have_count(1)

    api_admin_rooms_page.open_editor(api_window_room.number)
    RoomFormAssertions(api_admin_rooms_page.edit_dialog).has_values(changed)


@pytest.mark.regression
def test_guest_cannot_book_outside_the_availability_dates(
    page: Page, api_window_room: RoomResponse
) -> None:
    """
    Test that the room page rejects a stay outside the room's dates
    """

    # Given
    details_page: RoomDetailsPage = RoomDetailsPage(page)
    details_page.open_room(api_window_room.number)

    # When
    details_page.book("Early Guest", "2030-06-09", "2030-06-11")

    # Then
    expect(details_page.error).to_have_text(MESSAGE_ROOM_NOT_AVAILABLE)


@pytest.mark.regression
def test_staff_cannot_add_a_booking_outside_the_availability_dates(
    api_window_room: RoomResponse, api_admin_bookings_page: BookingsPage
) -> None:
    """
    Test that "Add booking" rejects a stay outside the room's dates and adds no row
    """

    # Given
    booking: BookingForm = (
        BookingBuilderUi(f"Room {api_window_room.number} ({api_window_room.type})")
        .with_dates("2030-06-19", "2030-06-21")
        .build()
    )

    # When
    api_admin_bookings_page.add_booking(booking)

    # Then
    expect(api_admin_bookings_page.error).to_have_text(MESSAGE_ROOM_NOT_AVAILABLE)
    expect(api_admin_bookings_page.get_row(booking.guest)).to_have_count(0)


@pytest.mark.regression
@pytest.mark.parametrize(
    ("checkin", "checkout"),
    [
        pytest.param("2030-06-09", "2030-06-12", id="checkin-only"),
        pytest.param(_FROM, "2030-06-21", id="checkout-only"),
    ],
)
def test_booking_cannot_be_moved_outside_the_availability_dates(
    api_window_room: RoomResponse,
    booking_steps_api: BookingStepsApi,
    api_admin_bookings_page: BookingsPage,
    checkin: str,
    checkout: str,
) -> None:
    """
    Test that changing either date of a booking to outside the room's dates is rejected
    """

    # Given
    booking: BookingResponse = booking_steps_api.create_booking(
        api_window_room.id,
        BookingBuilderApi(api_window_room.id).with_dates(_FROM, "2030-06-12").build(),
    )
    api_admin_bookings_page.reload()
    api_admin_bookings_page.open_editor(booking.guest_name)
    dialog: EditBookingDialog = api_admin_bookings_page.edit_dialog

    # When
    dialog.checkin_input.fill(checkin)
    dialog.checkout_input.fill(checkout)
    dialog.save()

    # Then
    expect(dialog.error).to_have_text(MESSAGE_ROOM_NOT_AVAILABLE)


@pytest.mark.regression
def test_booking_cannot_be_moved_to_a_room_not_available_for_its_dates(
    api_window_room: RoomResponse,
    api_booking: BookingResponse,
    api_admin_bookings_page: BookingsPage,
) -> None:
    """
    Test that moving a booking to a room whose dates do not fit the stay is rejected
    """

    # Given
    api_admin_bookings_page.open_editor(api_booking.guest_name)
    dialog: EditBookingDialog = api_admin_bookings_page.edit_dialog

    # When
    dialog.room_select.select_option(
        label=f"Room {api_window_room.number} ({api_window_room.type})"
    )
    dialog.save()

    # Then
    expect(dialog.error).to_have_text(MESSAGE_ROOM_NOT_AVAILABLE)


@pytest.mark.regression
def test_booking_outside_narrowed_dates_can_still_be_renamed(
    api_booking: BookingResponse, api_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that narrowing a room's dates keeps its bookings, and their other fields stay editable
    """

    # Given
    narrowed: RoomForm = (
        RoomBuilderUi.from_room(api_room).with_availability(available_from="2031-01-01").build()
    )
    api_admin_rooms_page.edit_room(api_room.number, narrowed)
    AdminRoomsPageAssertions(api_admin_rooms_page).has_status(
        MESSAGE_ROOM_UPDATED.format(number=api_room.number)
    )
    api_admin_rooms_page.header.open_bookings()
    bookings_page: BookingsPage = BookingsPage(api_admin_rooms_page.page)
    bookings_page.open_editor(api_booking.guest_name)
    new_guest: str = api_booking.guest_name + "-new"

    # When
    bookings_page.edit_dialog.guest_input.fill(new_guest)
    bookings_page.edit_dialog.save()

    # Then
    expect(bookings_page.edit_dialog.root).to_have_count(0)
    expect(bookings_page.get_row(new_guest)).to_have_count(1)
