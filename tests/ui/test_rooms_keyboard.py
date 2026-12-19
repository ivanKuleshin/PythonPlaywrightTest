"""Keyboard access to the rooms page."""

import pytest
from playwright.sync_api import Locator, expect

from api.models.responses.room_response import RoomResponse
from pages.models.room_form_model import Amenity
from pages.private.rooms_page import RoomsPage


@pytest.mark.regression
@pytest.mark.parametrize(
    "index",
    [
        pytest.param(0, id="rooms-to-bookings"),
        pytest.param(1, id="bookings-to-users"),
        pytest.param(2, id="users-to-theme"),
        pytest.param(3, id="theme-to-logout"),
        pytest.param(4, id="logout-to-number"),
        pytest.param(5, id="number-to-type"),
        pytest.param(6, id="type-to-price"),
        pytest.param(7, id="price-to-accessible"),
        pytest.param(8, id="accessible-to-description"),
        pytest.param(9, id="description-to-max-guests"),
        pytest.param(10, id="max-guests-to-wifi"),
        pytest.param(11, id="wifi-to-tv"),
        pytest.param(12, id="tv-to-balcony"),
        pytest.param(13, id="balcony-to-minibar"),
        pytest.param(14, id="minibar-to-sea-view"),
        pytest.param(15, id="sea-view-to-add"),
    ],
)
def test_tab_moves_to_the_next_rooms_control(rooms_page: RoomsPage, index: int) -> None:
    """
    Test the tab order through the staff navigation and add-room form
    """

    # Given
    controls: list[Locator] = [
        rooms_page.header.rooms_link,
        rooms_page.header.bookings_link,
        rooms_page.header.users_link,
        rooms_page.header.theme_toggle,
        rooms_page.header.logout_button,
        rooms_page.form.number_input,
        rooms_page.form.type_select,
        rooms_page.form.price_input,
        rooms_page.form.accessible_checkbox,
        rooms_page.form.description_input,
        rooms_page.form.max_guests_input,
        *(rooms_page.form.get_amenity_checkbox(amenity) for amenity in Amenity),
        rooms_page.add_button,
    ]

    # When
    controls[index].focus()
    rooms_page.page.keyboard.press("Tab")

    # Then
    expect(controls[index + 1]).to_be_focused()


@pytest.mark.regression
def test_tab_moves_from_edit_to_delete(existing_room: RoomResponse, rooms_page: RoomsPage) -> None:
    """
    Test that Tab moves from a room's Edit button to its Delete button
    """

    # When
    rooms_page.get_edit_button(existing_room.number).focus()
    rooms_page.page.keyboard.press("Tab")

    # Then
    expect(rooms_page.get_delete_button(existing_room.number)).to_be_focused()


@pytest.mark.regression
def test_enter_opens_edit_dialog(existing_room: RoomResponse, rooms_page: RoomsPage) -> None:
    """
    Test that Enter opens the Edit dialog and focuses its Number field
    """

    # When
    rooms_page.get_edit_button(existing_room.number).focus()
    rooms_page.page.keyboard.press("Enter")

    # Then
    expect(rooms_page.edit_dialog.root).to_be_visible()
    expect(rooms_page.edit_dialog.number_input).to_be_focused()
