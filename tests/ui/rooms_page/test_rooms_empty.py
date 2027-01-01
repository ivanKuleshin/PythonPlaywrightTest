"""Empty-room-table tests with a room list isolated to each test's tab."""

import pytest
from playwright.sync_api import Frame, Page, expect

from api.constants.known_issues import MACOS_WEBKIT_TAB_FOCUS
from api.mocks.clients.room_mock_client import RoomMockClient
from api.mocks.route_mock import RouteMock
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from api.steps.booking_steps_api import BookingStepsApi
from api.steps.room_steps_api import RoomStepsApi
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.common_assertions import assert_focused
from assertions.receptionist_rooms_page_assertions import ReceptionistRoomsPageAssertions
from assertions.rooms_page_assertions import HEADER_AND_ONE_ROW
from data_builders.ui.room_builder_ui import RoomBuilderUi
from data_builders.ui.room_row_builder_ui import RoomRowBuilderUi
from pages.models.room_form_model import RoomForm
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage

_ADMIN_COLSPAN: str = "7"
_RECEPTIONIST_COLSPAN: str = "6"


@pytest.fixture
def isolate_room_list(room_mock: RoomMockClient, room_steps_api: RoomStepsApi) -> RouteMock:
    """
    Show only this test's rooms; set before a role fixture opens the page
    """

    return room_mock.show_only(lambda: room_steps_api.created_room_numbers)


@pytest.mark.regression
@pytest.mark.empty_state
def test_empty_room_table_for_admin(
    isolate_room_list: RouteMock,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that an admin sees the empty row spanning all seven columns
    """

    # Then
    expect(api_admin_rooms_page.empty_cell).to_have_attribute("colspan", _ADMIN_COLSPAN)

    AdminRoomsPageAssertions(api_admin_rooms_page).has_empty_table()
    assert isolate_room_list.count >= 1


@pytest.mark.regression
@pytest.mark.empty_state
def test_adding_room_replaces_empty_row(
    isolate_room_list: RouteMock, api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
) -> None:
    """
    Test that adding the first room replaces the empty row
    """

    # Given
    room: RoomForm = RoomBuilderUi().build()
    room_steps_api.track_room(room.number)
    expect(api_admin_rooms_page.empty_cell).to_be_visible()

    # When
    api_admin_rooms_page.add_room(room)

    # Then
    AdminRoomsPageAssertions(api_admin_rooms_page).has_room_row(RoomRowBuilderUi(room).build())
    expect(api_admin_rooms_page.empty_cell).to_have_count(0)
    expect(api_admin_rooms_page.rows).to_have_count(HEADER_AND_ONE_ROW)
    assert isolate_room_list.count >= 1


@pytest.mark.regression
@pytest.mark.empty_state
@MACOS_WEBKIT_TAB_FOCUS
def test_tab_moves_from_show_all_to_first_room_action(
    isolate_room_list: RouteMock, api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
) -> None:
    """
    Test that Tab moves from the date filter's last button to the first room's Edit button
    """

    # Given
    room: RoomForm = RoomBuilderUi().build()
    room_steps_api.track_room(room.number)
    api_admin_rooms_page.add_room(room)
    AdminRoomsPageAssertions(api_admin_rooms_page).has_room_row(RoomRowBuilderUi(room).build())
    expect(api_admin_rooms_page.add_button).to_be_enabled()

    # When
    api_admin_rooms_page.date_filter.show_all_button.focus()
    api_admin_rooms_page.page.keyboard.press("Tab")

    # Then
    assert_focused(api_admin_rooms_page.get_edit_button(room.number))
    assert isolate_room_list.count >= 1


@pytest.mark.regression
@pytest.mark.empty_state
def test_deleting_last_room_restores_empty_row(
    isolate_room_list: RouteMock, api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
) -> None:
    """
    Test that deleting the last room restores the empty row without a reload
    """

    # Given
    room: RoomForm = RoomBuilderUi().build()
    room_steps_api.track_room(room.number)
    api_admin_rooms_page.add_room(room)
    AdminRoomsPageAssertions(api_admin_rooms_page).has_room_row(RoomRowBuilderUi(room).build())
    expect(api_admin_rooms_page.empty_cell).to_have_count(0)
    page: Page = api_admin_rooms_page.page
    navigations: list[str] = []

    def record_navigation(frame: Frame) -> None:
        if frame == page.main_frame:
            navigations.append(frame.url)

    page.on("framenavigated", record_navigation)
    try:
        # When
        api_admin_rooms_page.delete_room(room.number)

        # Then
        AdminRoomsPageAssertions(api_admin_rooms_page).has_empty_table()
        assert not navigations, f"rooms page navigated after deletion: {navigations}"
        assert isolate_room_list.count >= 1
    finally:
        page.remove_listener("framenavigated", record_navigation)


@pytest.mark.regression
@pytest.mark.empty_state
def test_date_filter_with_no_free_room_shows_the_unavailable_row(
    isolate_room_list: RouteMock,
    api_admin_rooms_page: AdminRoomsPage,
    room_steps_api: RoomStepsApi,
    booking_steps_api: BookingStepsApi,
) -> None:
    """
    Test that a filter that leaves no room shows one row saying so
    """

    # Given
    room: RoomResponse = room_steps_api.create_room()
    booking: BookingResponse = booking_steps_api.create_booking(room.id)
    api_admin_rooms_page.reload()
    expect(api_admin_rooms_page.get_row(room.number)).to_have_count(1)

    # When
    api_admin_rooms_page.filter_by_dates(booking.checkin, booking.checkout)

    # Then
    expect(api_admin_rooms_page.unavailable_cell).to_have_attribute("colspan", _ADMIN_COLSPAN)
    expect(api_admin_rooms_page.rows).to_have_count(HEADER_AND_ONE_ROW)
    assert isolate_room_list.count >= 1


@pytest.mark.regression
@pytest.mark.empty_state
def test_empty_room_table_for_receptionist(
    isolate_room_list: RouteMock,
    api_receptionist_rooms_page: ReceptionistRoomsPage,
) -> None:
    """
    Test that a receptionist sees the empty row spanning the six read-only columns
    """

    # Then
    expect(api_receptionist_rooms_page.empty_cell).to_have_attribute(
        "colspan",
        _RECEPTIONIST_COLSPAN,
    )

    ReceptionistRoomsPageAssertions(api_receptionist_rooms_page).has_empty_table()
    ReceptionistRoomsPageAssertions(api_receptionist_rooms_page).has_read_only_view()
    assert isolate_room_list.count >= 1
