"""Medium-priority UI tests for editing and dismissing room deletion."""

from dataclasses import replace

import pytest
from playwright.sync_api import expect
from tests.fixtures.rooms_fixtures import CreateRoom

from api.models.responses.room_response import RoomResponse
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.common_assertions import assert_focused
from data_builders.room_builder import RoomBuilder, build_room_row
from data_builders.room_constants import (
    CONFIRM_DELETE_ROOM,
    MESSAGE_ROOM_EXISTS,
    MESSAGE_ROOM_UPDATED,
    PRICE_TOO_LOW,
)
from known_issues import MACOS_WEBKIT_DIALOG_FOCUS
from pages.components.edit_room_dialog import EditRoomDialog
from pages.models.room_form_model import RoomForm
from pages.private.admin_rooms_page import AdminRoomsPage


@pytest.mark.regression
@pytest.mark.parametrize(
    "use_escape",
    [
        pytest.param(False, id="cancel", marks=MACOS_WEBKIT_DIALOG_FOCUS),
        pytest.param(True, id="escape", marks=MACOS_WEBKIT_DIALOG_FOCUS),
    ],
)
def test_discarding_edit_preserves_room_and_focus(
    api_room: RoomResponse, admin_rooms_page: AdminRoomsPage, use_escape: bool
) -> None:
    """
    Test that Cancel or Escape discards an edit and returns focus to the room's Edit button
    """

    # Given
    original: RoomForm = RoomBuilder.from_room(api_room).build_form()
    changed: RoomForm = replace(original, price="999")
    admin_rooms_page.open_editor(api_room.number)
    dialog: EditRoomDialog = admin_rooms_page.edit_dialog
    dialog.fill(changed)

    # When
    if use_escape:
        dialog.price_input.press("Escape")
    else:
        dialog.cancel()

    # Then
    expect(dialog.root).to_have_count(0)
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_no_messages()
    rooms.has_room_row(build_room_row(original))
    assert_focused(admin_rooms_page.get_edit_button(api_room.number))


@pytest.mark.regression
@pytest.mark.parametrize(
    "use_escape",
    [
        pytest.param(False, id="cancel"),
        pytest.param(True, id="escape"),
    ],
)
def test_discarded_edit_is_not_saved(
    api_room: RoomResponse, admin_rooms_page: AdminRoomsPage, use_escape: bool
) -> None:
    """
    Test that an edit discarded with Cancel or Escape is still absent after reload
    """

    # Given
    original: RoomForm = RoomBuilder.from_room(api_room).build_form()
    admin_rooms_page.open_editor(api_room.number)
    admin_rooms_page.edit_dialog.fill(replace(original, price="999"))
    if use_escape:
        admin_rooms_page.edit_dialog.price_input.press("Escape")
    else:
        admin_rooms_page.edit_dialog.cancel()
    expect(admin_rooms_page.edit_dialog.root).to_have_count(0)

    # When
    admin_rooms_page.page.reload()

    # Then
    AdminRoomsPageAssertions(admin_rooms_page).has_room_row(build_room_row(original))


@pytest.mark.regression
def test_invalid_edit_keeps_dialog_input_and_original_row(
    api_room: RoomResponse, admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that an invalid price shows an error inside the edit dialog and leaves the room unchanged
    """

    # Given
    original: RoomForm = RoomBuilder.from_room(api_room).build_form()
    invalid: RoomForm = replace(original, price="0")

    # When
    admin_rooms_page.edit_room(api_room.number, invalid)

    # Then
    dialog: EditRoomDialog = admin_rooms_page.edit_dialog
    expect(dialog.root).to_be_visible()
    expect(dialog.error).to_have_text(PRICE_TOO_LOW)
    expect(dialog.price_input).to_have_value(invalid.price)
    AdminRoomsPageAssertions(admin_rooms_page).has_room_row(build_room_row(original))


@pytest.mark.regression
def test_invalid_edit_can_be_corrected_and_saved(
    api_room: RoomResponse, admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that a corrected edit saves after an invalid price is rejected
    """

    # Given
    original: RoomForm = RoomBuilder.from_room(api_room).build_form()
    invalid: RoomForm = replace(original, price="0")
    corrected: RoomForm = replace(original, price="260")
    admin_rooms_page.edit_room(api_room.number, invalid)
    dialog: EditRoomDialog = admin_rooms_page.edit_dialog
    expect(dialog.error).to_have_text(PRICE_TOO_LOW)

    # When
    dialog.fill(corrected)
    dialog.save()

    # Then
    expect(dialog.root).to_have_count(0)
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_status(MESSAGE_ROOM_UPDATED.format(number=api_room.number))
    rooms.has_room_row(build_room_row(corrected))


@pytest.mark.regression
def test_edit_to_existing_room_number_is_rejected(
    api_room: RoomResponse, api_create_room: CreateRoom, admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that an exact duplicate room number is rejected without changing either room
    """

    # Given
    other_room: RoomResponse = api_create_room(RoomBuilder().build_request())
    admin_rooms_page.reload()
    expect(admin_rooms_page.get_row(other_room.number)).to_have_count(1)
    original: RoomForm = RoomBuilder.from_room(api_room).build_form()
    other: RoomForm = RoomBuilder.from_room(other_room).build_form()
    duplicate: RoomForm = replace(original, number=other_room.number)

    # When
    admin_rooms_page.edit_room(api_room.number, duplicate)

    # Then
    dialog: EditRoomDialog = admin_rooms_page.edit_dialog
    expect(dialog.root).to_be_visible()
    expect(dialog.error).to_have_text(MESSAGE_ROOM_EXISTS.format(number=other_room.number))
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_room_row(build_room_row(original))
    rooms.has_room_row(build_room_row(other))


@pytest.mark.regression
def test_dismissing_delete_keeps_room(
    api_room: RoomResponse, admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that dismissing the delete confirmation leaves the room and messages unchanged
    """

    # Given
    original: RoomForm = RoomBuilder.from_room(api_room).build_form()

    # When
    confirmation: str = admin_rooms_page.delete_room(api_room.number, accept=False)

    # Then
    assert confirmation == CONFIRM_DELETE_ROOM.format(number=api_room.number)
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_room_row(build_room_row(original))
    rooms.has_no_messages()


@pytest.mark.regression
def test_room_remains_after_dismissing_delete_and_reloading(
    api_room: RoomResponse, admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that a room still exists after dismissing deletion and reloading the page
    """

    # Given
    original: RoomForm = RoomBuilder.from_room(api_room).build_form()
    admin_rooms_page.delete_room(api_room.number, accept=False)

    # When
    admin_rooms_page.page.reload()

    # Then
    AdminRoomsPageAssertions(admin_rooms_page).has_room_row(build_room_row(original))
