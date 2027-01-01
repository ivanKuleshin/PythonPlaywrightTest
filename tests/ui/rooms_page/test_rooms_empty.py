"""Empty-room-table tests with a room list isolated to each test's tab."""

from collections.abc import Iterator
from pathlib import Path
from urllib.parse import urljoin

import pytest
from playwright.sync_api import APIRequestContext, Frame, Page, Route, expect

from api.clients.room_client import RoomClient
from api.constants.endpoints import Endpoints
from api.constants.known_issues import MACOS_WEBKIT_TAB_FOCUS
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from api.steps.booking_steps_api import BookingStepsApi
from api.steps.room_steps_api import RoomStepsApi
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.common_assertions import assert_focused
from assertions.receptionist_rooms_page_assertions import ReceptionistRoomsPageAssertions
from assertions.rooms_page_assertions import HEADER_AND_ONE_ROW
from config import settings
from data_builders.ui.room_builder_ui import RoomBuilderUi
from data_builders.ui.room_row_builder_ui import RoomRowBuilderUi
from pages.models.room_form_model import RoomForm
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage

_PROJECT_ROOT: Path = Path(__file__).resolve().parents[3]
_EMPTY_ROOMS_JSON: Path = _PROJECT_ROOT / "src/resources/json/responses/empty_rooms.json"
_ADMIN_COLSPAN: str = "7"
_RECEPTIONIST_COLSPAN: str = "6"


@pytest.fixture
def isolate_room_list(
    page: Page, room_steps_api: RoomStepsApi, api_request: APIRequestContext
) -> Iterator[None]:
    """
    Show only this test's rooms and pass writes through to the app unchanged
    """

    rooms_url: str = urljoin(settings.base_url, Endpoints.ROOMS)
    empty_body: bytes = _EMPTY_ROOMS_JSON.read_bytes()

    def handle_room_list_route(route: Route) -> None:
        """
        Partial mock of GET /api/rooms, called by Playwright for each request to that URL.

        The page sees only the rooms this test registered in room_steps_api, with their real
        data from the app. Rooms of other tests are hidden. With no such room, the page gets
        the captured empty list. Other methods are not mocked.
        """

        # POST shares this URL but must reach the real app.
        if route.request.method != "GET":
            route.continue_()
            return

        if room_steps_api.created_room_numbers:
            owned_rooms: list[RoomResponse] = _get_owned_rooms(
                api_request, room_steps_api.created_room_numbers
            )
            route.fulfill(json=[room.model_dump(mode="json") for room in owned_rooms])
        else:
            route.fulfill(status=200, content_type="application/json", body=empty_body)

    # Register the exact URL before either role fixture signs in.
    page.route(rooms_url, handle_room_list_route)
    try:
        yield
    finally:
        # Let in-flight handlers finish before logout.
        page.unroute_all(behavior="wait")


@pytest.mark.regression
@pytest.mark.empty_state
@pytest.mark.usefixtures("isolate_room_list")
def test_empty_room_table_for_admin(api_admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that an admin sees the empty row spanning all seven columns
    """

    # Then
    expect(api_admin_rooms_page.empty_cell).to_have_attribute("colspan", _ADMIN_COLSPAN)

    AdminRoomsPageAssertions(api_admin_rooms_page).has_empty_table()


@pytest.mark.regression
@pytest.mark.empty_state
@pytest.mark.usefixtures("isolate_room_list")
def test_adding_room_replaces_empty_row(
    api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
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


@pytest.mark.regression
@pytest.mark.empty_state
@pytest.mark.usefixtures("isolate_room_list")
@MACOS_WEBKIT_TAB_FOCUS
def test_tab_moves_from_show_all_to_first_room_action(
    api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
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


@pytest.mark.regression
@pytest.mark.empty_state
@pytest.mark.usefixtures("isolate_room_list")
def test_deleting_last_room_restores_empty_row(
    api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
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
    finally:
        page.remove_listener("framenavigated", record_navigation)


@pytest.mark.regression
@pytest.mark.empty_state
@pytest.mark.usefixtures("isolate_room_list")
def test_date_filter_with_no_free_room_shows_the_unavailable_row(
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


@pytest.mark.regression
@pytest.mark.empty_state
@pytest.mark.usefixtures("isolate_room_list")
def test_empty_room_table_for_receptionist(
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


def _get_owned_rooms(api_request: APIRequestContext, room_numbers: list[str]) -> list[RoomResponse]:
    all_rooms: list[RoomResponse] = RoomClient(api_request).get_rooms()
    return [room for room in all_rooms if room.number in room_numbers]
