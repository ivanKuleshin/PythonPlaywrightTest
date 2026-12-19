"""Empty-room-table tests. They need an app with no rooms, so CI runs them alone."""

import pytest
from playwright.sync_api import APIRequestContext, expect

from api.clients.get_rooms_client import GetRoomsClient
from api.models.requests.user_request import UserRequest
from api.models.responses.room_response import RoomResponse
from assertions.common_assertions import assert_focused
from assertions.header_assertions import PrivateHeaderAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from data_builders.room_builder import RoomBuilder, build_room_row
from data_builders.user_builder import ADMIN_ROLE_LABEL
from known_issues import MACOS_WEBKIT_TAB_FOCUS
from pages.models.room_form_model import RoomForm
from pages.private.rooms_page import RoomsPage
from pages.public.login_page import LoginPage

_ADMIN_COLSPAN: str = "7"
_RECEPTIONIST_COLSPAN: str = "6"
# the header row plus one data row (the empty-state row or a single room)
_HEADER_AND_ONE_ROW: int = 2


@pytest.fixture(autouse=True)
def app_has_no_rooms(api_request: APIRequestContext) -> None:
    """
    Fail with a clear message when rooms are left in the app
    """

    rooms: list[RoomResponse] = GetRoomsClient(api_request).get_rooms()
    assert not rooms, f"app is not empty: {len(rooms)} rooms ({[r.number for r in rooms]})"


@pytest.mark.regression
@pytest.mark.empty_state
def test_empty_room_table_for_admin(rooms_page: RoomsPage) -> None:
    """
    Test that an admin sees the admin controls and the empty row spanning all seven columns
    """

    # Then
    expect(rooms_page.empty_cell).to_be_visible()
    expect(rooms_page.empty_cell).to_have_attribute("colspan", _ADMIN_COLSPAN)
    expect(rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)

    header: PrivateHeaderAssertions = PrivateHeaderAssertions(rooms_page.header)
    header.has_current_user(settings.admin_username, ADMIN_ROLE_LABEL)
    header.has_bookings_and_users_links()
    RoomsPageAssertions(rooms_page).has_empty_form()


@pytest.mark.regression
@pytest.mark.empty_state
def test_adding_room_replaces_empty_row(
    rooms_page: RoomsPage, created_room_numbers: list[str]
) -> None:
    """
    Test that adding the first room replaces the empty row
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    created_room_numbers.append(room.number)
    expect(rooms_page.empty_cell).to_be_visible()

    # When
    rooms_page.add_room(room)

    # Then
    RoomsPageAssertions(rooms_page).has_room_row(build_room_row(room))
    expect(rooms_page.empty_cell).to_have_count(0)
    expect(rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)


@pytest.mark.regression
@pytest.mark.empty_state
@MACOS_WEBKIT_TAB_FOCUS
def test_tab_moves_from_add_to_first_room_action(
    rooms_page: RoomsPage, created_room_numbers: list[str]
) -> None:
    """
    Test that Tab moves from Add room to the first room's Edit button
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    created_room_numbers.append(room.number)
    rooms_page.add_room(room)
    RoomsPageAssertions(rooms_page).has_room_row(build_room_row(room))
    expect(rooms_page.add_button).to_be_enabled()

    # When
    rooms_page.add_button.focus()
    rooms_page.page.keyboard.press("Tab")

    # Then
    assert_focused(rooms_page.get_edit_button(room.number))


@pytest.mark.regression
@pytest.mark.empty_state
def test_deleting_last_room_restores_empty_row(
    rooms_page: RoomsPage, created_room_numbers: list[str]
) -> None:
    """
    Test that deleting the last room restores the empty row without a reload
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    created_room_numbers.append(room.number)
    rooms_page.add_room(room)
    RoomsPageAssertions(rooms_page).has_room_row(build_room_row(room))

    # When
    rooms_page.delete_room(room.number)

    # Then
    expect(rooms_page.empty_cell).to_be_visible()
    expect(rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)


@pytest.mark.regression
@pytest.mark.empty_state
def test_empty_room_table_for_receptionist(
    receptionist: UserRequest, login_page: LoginPage
) -> None:
    """
    Test that a receptionist sees the empty row spanning the six read-only columns
    """

    # When
    login_page.login(receptionist.username, receptionist.password)
    rooms_page: RoomsPage = RoomsPage(login_page.page)

    # Then
    # the empty row is drawn after the page knows the role, so wait for it before the hidden checks
    expect(rooms_page.empty_cell).to_be_visible()
    expect(rooms_page.empty_cell).to_have_attribute("colspan", _RECEPTIONIST_COLSPAN)
    expect(rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)

    RoomsPageAssertions(rooms_page).has_read_only_view()
