"""Empty-room-table tests. They need an app with no rooms, so CI runs them alone."""

import pytest
from playwright.sync_api import APIRequestContext, expect

from api.clients.get_rooms_client import GetRoomsClient
from api.models.responses.room_response import RoomResponse
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.common_assertions import assert_focused
from assertions.receptionist_rooms_page_assertions import ReceptionistRoomsPageAssertions
from data_builders.room_builder import RoomBuilder, build_room_row
from known_issues import MACOS_WEBKIT_TAB_FOCUS
from pages.models.room_form_model import RoomForm
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage

_ADMIN_COLSPAN: str = "7"
_RECEPTIONIST_COLSPAN: str = "6"
# the header row plus one data row (the empty-state row or a single room)
_HEADER_AND_ONE_ROW: int = 2


# Run for every test in this file because they all require the app's room list to start empty.
@pytest.fixture(autouse=True)
def app_has_no_rooms(api_request: APIRequestContext) -> None:
    """
    Fail with a clear message when rooms are left in the app
    """

    rooms: list[RoomResponse] = GetRoomsClient(api_request).get_rooms()
    assert not rooms, f"app is not empty: {len(rooms)} rooms ({[r.number for r in rooms]})"


@pytest.mark.regression
@pytest.mark.empty_state
def test_empty_room_table_for_admin(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that an admin sees the empty row spanning all seven columns
    """

    # Then
    expect(admin_rooms_page.empty_cell).to_be_visible()
    expect(admin_rooms_page.empty_cell).to_have_attribute("colspan", _ADMIN_COLSPAN)
    expect(admin_rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)


@pytest.mark.regression
@pytest.mark.empty_state
def test_adding_room_replaces_empty_row(
    admin_rooms_page: AdminRoomsPage, created_room_numbers: list[str]
) -> None:
    """
    Test that adding the first room replaces the empty row
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    created_room_numbers.append(room.number)
    expect(admin_rooms_page.empty_cell).to_be_visible()

    # When
    admin_rooms_page.add_room(room)

    # Then
    AdminRoomsPageAssertions(admin_rooms_page).has_room_row(build_room_row(room))
    expect(admin_rooms_page.empty_cell).to_have_count(0)
    expect(admin_rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)


@pytest.mark.regression
@pytest.mark.empty_state
@MACOS_WEBKIT_TAB_FOCUS
def test_tab_moves_from_add_to_first_room_action(
    admin_rooms_page: AdminRoomsPage, created_room_numbers: list[str]
) -> None:
    """
    Test that Tab moves from Add room to the first room's Edit button
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    created_room_numbers.append(room.number)
    admin_rooms_page.add_room(room)
    AdminRoomsPageAssertions(admin_rooms_page).has_room_row(build_room_row(room))
    expect(admin_rooms_page.add_button).to_be_enabled()

    # When
    admin_rooms_page.add_button.focus()
    admin_rooms_page.page.keyboard.press("Tab")

    # Then
    assert_focused(admin_rooms_page.get_edit_button(room.number))


@pytest.mark.regression
@pytest.mark.empty_state
def test_deleting_last_room_restores_empty_row(
    admin_rooms_page: AdminRoomsPage, created_room_numbers: list[str]
) -> None:
    """
    Test that deleting the last room restores the empty row without a reload
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    created_room_numbers.append(room.number)
    admin_rooms_page.add_room(room)
    AdminRoomsPageAssertions(admin_rooms_page).has_room_row(build_room_row(room))

    # When
    admin_rooms_page.delete_room(room.number)

    # Then
    expect(admin_rooms_page.empty_cell).to_be_visible()
    expect(admin_rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)


@pytest.mark.regression
@pytest.mark.empty_state
def test_empty_room_table_for_receptionist(receptionist_rooms_page: ReceptionistRoomsPage) -> None:
    """
    Test that a receptionist sees the empty row spanning the six read-only columns
    """

    # Then
    expect(receptionist_rooms_page.empty_cell).to_be_visible()
    expect(receptionist_rooms_page.empty_cell).to_have_attribute("colspan", _RECEPTIONIST_COLSPAN)
    expect(receptionist_rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)

    ReceptionistRoomsPageAssertions(receptionist_rooms_page).has_read_only_view()
