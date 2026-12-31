"""Keyboard access to the rooms page."""

import pytest
from playwright.sync_api import Locator, expect

from api.constants.known_issues import MACOS_WEBKIT_TAB_FOCUS
from api.models.responses.room_response import RoomResponse
from assertions.common_assertions import assert_focused
from pages.components.edit_room_dialog import EditRoomDialog
from pages.models.room_form_model import Amenity
from pages.private.admin_rooms_page import AdminRoomsPage


@pytest.mark.regression
@pytest.mark.parametrize(
    "index",
    [
        pytest.param(0, id="rooms-to-bookings", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(1, id="bookings-to-users", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(2, id="users-to-theme", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(3, id="theme-to-logout", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(4, id="logout-to-number"),
        pytest.param(5, id="number-to-type"),
        pytest.param(6, id="type-to-price"),
        pytest.param(7, id="price-to-accessible", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(8, id="accessible-to-description"),
        pytest.param(9, id="description-to-max-guests"),
        pytest.param(10, id="max-guests-to-wifi", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(11, id="wifi-to-tv", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(12, id="tv-to-balcony", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(13, id="balcony-to-minibar", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(14, id="minibar-to-sea-view", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(15, id="sea-view-to-available-from"),
    ],
)
def test_tab_moves_to_the_next_rooms_control(
    api_admin_rooms_page: AdminRoomsPage, index: int
) -> None:
    """
    Test the tab order through the staff navigation and add-room form
    """

    # Given
    controls: list[Locator] = [
        api_admin_rooms_page.header.rooms_link,
        api_admin_rooms_page.header.bookings_link,
        api_admin_rooms_page.header.users_link,
        api_admin_rooms_page.header.theme_toggle,
        api_admin_rooms_page.header.logout_button,
        api_admin_rooms_page.form.number_input,
        api_admin_rooms_page.form.type_select,
        api_admin_rooms_page.form.price_input,
        api_admin_rooms_page.form.accessible_checkbox,
        api_admin_rooms_page.form.description_input,
        api_admin_rooms_page.form.max_guests_input,
        *(api_admin_rooms_page.form.get_amenity_checkbox(amenity) for amenity in Amenity),
        api_admin_rooms_page.form.available_from_input,
    ]

    # When
    controls[index].focus()
    api_admin_rooms_page.page.keyboard.press("Tab")

    # Then
    assert_focused(controls[index + 1])


@pytest.mark.regression
def test_shift_tab_moves_from_add_to_available_to(api_admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that Shift+Tab moves from Add room back to the Available to date
    """

    # When
    api_admin_rooms_page.add_button.focus()
    api_admin_rooms_page.page.keyboard.press("Shift+Tab")

    # Then
    assert_focused(api_admin_rooms_page.form.available_to_input)


@pytest.mark.regression
def test_tab_moves_from_add_to_the_date_filter(api_admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that Tab moves from Add room to the date filter's Check-in
    """

    # When
    api_admin_rooms_page.add_button.focus()
    api_admin_rooms_page.page.keyboard.press("Tab")

    # Then
    assert_focused(api_admin_rooms_page.date_filter.checkin_input)


@pytest.mark.regression
@MACOS_WEBKIT_TAB_FOCUS
def test_tab_moves_from_edit_to_delete(
    api_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that Tab moves from a room's Edit button to its Delete button
    """

    # When
    api_admin_rooms_page.get_edit_button(api_room.number).focus()
    api_admin_rooms_page.page.keyboard.press("Tab")

    # Then
    assert_focused(api_admin_rooms_page.get_delete_button(api_room.number))


@pytest.mark.regression
@MACOS_WEBKIT_TAB_FOCUS
def test_shift_tab_moves_from_delete_to_edit(
    api_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that Shift+Tab moves from a room's Delete button back to its Edit button
    """

    # When
    api_admin_rooms_page.get_delete_button(api_room.number).focus()
    api_admin_rooms_page.page.keyboard.press("Shift+Tab")

    # Then
    assert_focused(api_admin_rooms_page.get_edit_button(api_room.number))


@pytest.mark.regression
@pytest.mark.parametrize(
    ("start", "end"),
    [
        pytest.param(0, 1, id="price-to-accessible", marks=MACOS_WEBKIT_TAB_FOCUS),
        pytest.param(2, 3, id="last-amenity-to-available-from"),
        pytest.param(4, 5, id="save-to-cancel", marks=MACOS_WEBKIT_TAB_FOCUS),
    ],
)
def test_tab_moves_to_the_next_edit_dialog_control(
    api_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage, start: int, end: int
) -> None:
    """
    Test that Tab reaches the edit dialog checkboxes, dates and buttons in order
    """

    # Given
    api_admin_rooms_page.open_editor(api_room.number)
    dialog: EditRoomDialog = api_admin_rooms_page.edit_dialog
    controls: list[Locator] = [
        dialog.price_input,
        dialog.accessible_checkbox,
        dialog.get_amenity_checkbox(Amenity.SEA_VIEW),
        dialog.available_from_input,
        dialog.save_button,
        dialog.cancel_button,
    ]
    controls[start].focus()

    # When
    api_admin_rooms_page.page.keyboard.press("Tab")

    # Then
    assert_focused(controls[end])


@pytest.mark.regression
def test_enter_opens_edit_dialog(
    api_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that Enter opens the Edit dialog and focuses its Number field
    """

    # When
    api_admin_rooms_page.get_edit_button(api_room.number).focus()
    api_admin_rooms_page.page.keyboard.press("Enter")

    # Then
    expect(api_admin_rooms_page.edit_dialog.root).to_be_visible()
    expect(api_admin_rooms_page.edit_dialog.number_input).to_be_focused()


@pytest.mark.regression
def test_escape_returns_focus_after_opening_edit_with_enter(
    api_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that Escape returns focus to Edit after opening the dialog with Enter
    """

    # Given
    api_admin_rooms_page.get_edit_button(api_room.number).focus()
    api_admin_rooms_page.page.keyboard.press("Enter")
    expect(api_admin_rooms_page.edit_dialog.number_input).to_be_focused()

    # When
    api_admin_rooms_page.page.keyboard.press("Escape")

    # Then
    expect(api_admin_rooms_page.edit_dialog.root).to_have_count(0)
    expect(api_admin_rooms_page.get_edit_button(api_room.number)).to_be_focused()
