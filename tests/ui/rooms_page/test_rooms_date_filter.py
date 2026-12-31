"""UI tests for the date filter of the rooms page."""

from datetime import date, timedelta
from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, Route, expect

from api.constants.endpoints import Endpoints
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from api.steps.booking_steps_api import BookingStepsApi
from api.steps.room_steps_api import RoomStepsApi
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from data_builders.api.booking_builder_api import BookingBuilderApi
from data_builders.api.room_builder_api import RoomBuilderApi
from data_builders.ui.room_builder_ui import RoomBuilderUi
from pages.components.room_date_filter import RoomDateFilter
from pages.models.room_form_model import RoomForm
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage

_BOOKED_FROM: str = "2030-03-10"
_BOOKED_TO: str = "2030-03-13"


@pytest.fixture
def api_booked_room(
    room_steps_api: RoomStepsApi, booking_steps_api: BookingStepsApi
) -> RoomResponse:
    """
    A room booked for the nights of _BOOKED_FROM to _BOOKED_TO
    """

    room: RoomResponse = room_steps_api.create_room()
    booking_steps_api.create_booking(
        room.id, BookingBuilderApi(room.id).with_dates(_BOOKED_FROM, _BOOKED_TO).build()
    )
    return room


@pytest.mark.smoke
def test_date_filter_hides_the_booked_room_and_show_all_brings_it_back(
    api_room: RoomResponse, api_booked_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that "Filter" keeps only free rooms and "Show all" clears the dates and the filter
    """

    # Given
    api_admin_rooms_page.filter_by_dates(_BOOKED_FROM, _BOOKED_TO)
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)
    expect(api_admin_rooms_page.get_row(api_room.number)).to_have_count(1)

    # When
    api_admin_rooms_page.show_all_rooms()

    # Then
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(1)
    expect(api_admin_rooms_page.get_row(api_room.number)).to_have_count(1)
    expect(api_admin_rooms_page.date_filter.checkin_input).to_have_value("")
    expect(api_admin_rooms_page.date_filter.checkout_input).to_have_value("")


@pytest.mark.regression
@pytest.mark.parametrize(
    ("checkin", "checkout", "is_free"),
    [
        pytest.param("2030-03-08", _BOOKED_FROM, True, id="ends-on-booked-checkin"),
        pytest.param(_BOOKED_TO, "2030-03-15", True, id="starts-on-booked-checkout"),
        pytest.param("2030-03-09", "2030-03-11", False, id="overlaps-start"),
        pytest.param("2030-03-12", "2030-03-14", False, id="overlaps-end"),
        pytest.param("2030-03-11", "2030-03-12", False, id="inside"),
        pytest.param("2030-03-09", "2030-03-14", False, id="covers"),
    ],
)
def test_date_filter_follows_the_booked_nights(
    api_booked_room: RoomResponse,
    room_steps_api: RoomStepsApi,
    api_admin_rooms_page: AdminRoomsPage,
    checkin: str,
    checkout: str,
    is_free: bool,
) -> None:
    """
    Test that a room is filtered out only when the dates overlap one of its bookings
    """

    # Given
    # never free in 2030: its row disappearing shows that the filter has been applied
    closed_room: RoomResponse = room_steps_api.create_room(
        RoomBuilderApi().with_availability(available_from="2031-01-01").build()
    )
    api_admin_rooms_page.reload()
    expect(api_admin_rooms_page.get_row(closed_room.number)).to_have_count(1)

    # When
    api_admin_rooms_page.filter_by_dates(checkin, checkout)

    # Then
    expect(api_admin_rooms_page.get_row(closed_room.number)).to_have_count(0)
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(int(is_free))


@pytest.mark.regression
def test_date_filter_counts_a_cancelled_booking_as_free(
    api_booking: BookingResponse,
    api_room: RoomResponse,
    api_booked_room: RoomResponse,
    booking_steps_api: BookingStepsApi,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that a booking cancelled by its guest does not hide the room
    """

    # Given
    booking_steps_api.cancel_booking(api_booking.reference)
    # the other booked room disappearing shows that the next filter has been applied
    booking_steps_api.create_booking(
        api_booked_room.id,
        BookingBuilderApi(api_booked_room.id)
        .with_dates(api_booking.checkin, api_booking.checkout)
        .build(),
    )

    # When
    api_admin_rooms_page.filter_by_dates(api_booking.checkin, api_booking.checkout)

    # Then
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)
    expect(api_admin_rooms_page.get_row(api_room.number)).to_have_count(1)


@pytest.mark.regression
@pytest.mark.parametrize(
    ("checkin", "checkout", "alert"),
    [
        pytest.param(
            "2030-03-13", "2030-03-10", "checkout must be after checkin", id="reversed-dates"
        ),
        pytest.param(
            (date.today() - timedelta(days=1)).isoformat(),
            "2030-03-10",
            "checkin must not be in the past",
            id="past-checkin",
        ),
        pytest.param(
            "",
            "2030-03-10",
            "Check-in: Input should be a valid date or datetime, input is too short",
            id="empty-checkin",
        ),
    ],
)
def test_bad_filter_dates_show_an_error_and_keep_the_table(
    api_room: RoomResponse,
    api_booked_room: RoomResponse,
    api_admin_rooms_page: AdminRoomsPage,
    checkin: str,
    checkout: str,
    alert: str,
) -> None:
    """
    Test that dates the search rejects show its error and leave the filtered table as it was
    """

    # Given
    api_admin_rooms_page.filter_by_dates(_BOOKED_FROM, _BOOKED_TO)
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)

    # When
    api_admin_rooms_page.filter_by_dates(checkin, checkout)

    # Then
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)
    expect(api_admin_rooms_page.get_row(api_room.number)).to_have_count(1)

    RoomsPageAssertions(api_admin_rooms_page).has_error(alert)


@pytest.mark.regression
def test_date_filter_stays_on_after_adding_a_room(
    api_booked_room: RoomResponse,
    room_steps_api: RoomStepsApi,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that the table is still filtered when it reloads after a room is added
    """

    # Given
    api_admin_rooms_page.filter_by_dates(_BOOKED_FROM, _BOOKED_TO)
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)
    room: RoomForm = RoomBuilderUi().build()
    room_steps_api.track_room(room.number)

    # When
    api_admin_rooms_page.add_room(room)

    # Then
    expect(api_admin_rooms_page.get_row(room.number)).to_have_count(1)
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)


@pytest.mark.regression
def test_date_filter_stays_on_after_editing_a_room(
    api_room: RoomResponse, api_booked_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that the table is still filtered when it reloads after a saved edit
    """

    # Given
    api_admin_rooms_page.filter_by_dates(_BOOKED_FROM, _BOOKED_TO)
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)
    changed: RoomForm = RoomBuilderUi.from_room(api_room).with_price(260).build()

    # When
    api_admin_rooms_page.edit_room(api_room.number, changed)

    # Then
    # the new price shows that the table has been drawn again
    expect(api_admin_rooms_page.get_row(api_room.number).filter(has_text="$260")).to_have_count(1)
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)


@pytest.mark.regression
def test_date_filter_stays_on_after_deleting_a_room(
    api_room: RoomResponse, api_booked_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that the table is still filtered when it reloads after a room is deleted
    """

    # Given
    api_admin_rooms_page.filter_by_dates(_BOOKED_FROM, _BOOKED_TO)
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)

    # When
    api_admin_rooms_page.delete_room(api_room.number)

    # Then
    expect(api_admin_rooms_page.get_row(api_room.number)).to_have_count(0)
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)


@pytest.mark.regression
def test_edit_that_removes_the_row_from_the_filter_moves_focus_to_number(
    api_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that focus is not lost when a saved edit takes the room out of the filtered table
    """

    # Given
    api_admin_rooms_page.filter_by_dates(_BOOKED_FROM, _BOOKED_TO)
    changed: RoomForm = (
        RoomBuilderUi.from_room(api_room).with_availability(available_from="2031-01-01").build()
    )

    # When
    api_admin_rooms_page.edit_room(api_room.number, changed)

    # Then
    expect(api_admin_rooms_page.get_row(api_room.number)).to_have_count(0)
    expect(api_admin_rooms_page.form.number_input).to_be_focused()


@pytest.mark.regression
def test_date_filter_buttons_keep_focus_when_pressed_by_keyboard(
    api_booked_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that "Filter" and "Show all" still have focus after Enter and the table update
    """

    # Given
    date_filter: RoomDateFilter = api_admin_rooms_page.date_filter
    date_filter.fill(_BOOKED_FROM, _BOOKED_TO)

    # When
    date_filter.filter_button.press("Enter")

    # Then
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)
    expect(date_filter.filter_button).to_be_focused()

    # When
    date_filter.show_all_button.press("Enter")

    # Then
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(1)
    expect(date_filter.show_all_button).to_be_focused()


@pytest.mark.regression
def test_slow_reload_does_not_bring_back_a_removed_filter(
    api_booked_room: RoomResponse,
    room_steps_api: RoomStepsApi,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that "Show all" wins over a reload that started earlier and ends later
    """

    # Given
    api_admin_rooms_page.filter_by_dates(_BOOKED_FROM, _BOOKED_TO)
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(0)
    room: RoomForm = RoomBuilderUi().build()
    room_steps_api.track_room(room.number)
    page: Page = api_admin_rooms_page.page
    rooms_url: str = urljoin(settings.base_url, Endpoints.ROOMS)
    held: list[Route] = []

    def hold_first_list_request(route: Route) -> None:
        # POST shares this URL and must reach the app
        if route.request.method == "GET" and not held:
            held.append(route)
            return
        route.continue_()

    page.route(rooms_url, hold_first_list_request)

    # When
    with page.expect_request(lambda request: request.url == rooms_url and request.method == "GET"):
        api_admin_rooms_page.add_room(room)
    api_admin_rooms_page.show_all_rooms()
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(1)
    held[0].continue_()
    # "Add room" is enabled again only when the held reload has ended
    expect(api_admin_rooms_page.add_button).to_be_enabled()

    # Then
    expect(api_admin_rooms_page.get_row(api_booked_room.number)).to_have_count(1)


@pytest.mark.regression
def test_receptionist_can_filter_rooms_by_date(
    api_room: RoomResponse,
    api_booked_room: RoomResponse,
    api_receptionist_rooms_page: ReceptionistRoomsPage,
) -> None:
    """
    Test that the date filter works on the read-only rooms page
    """

    # When
    api_receptionist_rooms_page.filter_by_dates(_BOOKED_FROM, _BOOKED_TO)

    # Then
    expect(api_receptionist_rooms_page.get_row(api_booked_room.number)).to_have_count(0)
    expect(api_receptionist_rooms_page.get_row(api_room.number)).to_have_count(1)
