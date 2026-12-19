"""UI tests for the rooms page."""

from dataclasses import replace

import pytest
from playwright.sync_api import APIRequestContext, expect

from api.clients.delete_booking_client import DeleteBookingClient
from api.models.requests.user_request import UserRequest
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from assertions.header_assertions import PrivateHeaderAssertions
from assertions.room_form_assertions import RoomFormAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from data_builders.room_builder import RoomBuilder, unique_room_number
from data_builders.room_constants import (
    MAX_DESCRIPTION_LENGTH,
    MAX_NUMBER_LENGTH,
    MAX_PRICE,
    ROOM_NUMBER_WITH_SPACE,
    TOO_LONG_ROOM_NUMBER,
)
from pages.components.edit_room_dialog import EditRoomDialog
from pages.models.room_form_model import Amenity, RoomForm, RoomType
from pages.private.rooms_page import RoomsPage
from pages.public.login_page import LoginPage

_MESSAGE_ROOM_ADDED: str = "Room {number} added"
_MESSAGE_ROOM_UPDATED: str = "Room {number} updated"
_MESSAGE_ROOM_DELETED: str = "Room {number} deleted"
_MESSAGE_ROOM_EXISTS: str = "room {number} already exists"
_CONFIRM_DELETE: str = "Delete room {number}?"
_ERROR_ROOM_HAS_BOOKINGS: str = "room has bookings"
_RECEPTIONIST_ROLE_LABEL: str = "Receptionist"
_PRICE_TOO_LOW: str = "Price: Input should be greater than 0"
_PRICE_TOO_HIGH: str = f"Price: Input should be less than or equal to {MAX_PRICE}"
_NUMBER_TOO_LONG: str = f"Number: String should have at most {MAX_NUMBER_LENGTH} characters"
_NUMBER_BAD_PATTERN: str = "Number: String should match pattern '^[A-Za-z0-9-]+$'"
_MAX_GUESTS_TOO_LOW: str = "Max guests: Input should be greater than or equal to 1"
_MAX_GUESTS_TOO_HIGH: str = "Max guests: Input should be less than or equal to 6"
_DESCRIPTION_TOO_LONG: str = (
    f"Description: String should have at most {MAX_DESCRIPTION_LENGTH} characters"
)

"""
Here we test multi-browser approach.
- To run tests only for Safari, use: uv run pytest tests/ui/test_rooms.py -n auto --browser webkit.
- To run tests only for Chrome, use: uv run pytest tests/ui/test_rooms.py -n auto --browser chromium
"""


@pytest.mark.only_browser("chromium")
@pytest.mark.smoke
def test_rooms_page_shows_main_elements_on_start(rooms_page: RoomsPage) -> None:
    """
    Test that the freshly opened rooms page shows the header, an empty add-room form
    and the table
    """

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_header()
    rooms.has_empty_form()
    rooms.has_no_messages()
    rooms.has_table()


@pytest.mark.only_browser("chromium")
@pytest.mark.smoke
def test_add_room_with_all_fields(
    rooms_page: RoomsPage,
    created_room_numbers: list[str],
) -> None:
    """
    Test that a room added with every field shows in the table and the form is cleared
    """

    # Given
    room: RoomForm = (
        RoomBuilder()
        .with_type(RoomType.SUITE)
        .with_price(250)
        .with_accessible(True)
        .with_description("Test room")
        .with_max_guests(4)
        .with_amenities(Amenity.WIFI, Amenity.SEA_VIEW)
        .build_form()
    )
    created_room_numbers.append(room.number)

    # When
    rooms_page.add_room(room)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_status(_MESSAGE_ROOM_ADDED.format(number=room.number))
    expect(rooms_page.error).to_be_empty()
    rooms.has_room_row(room)
    rooms.has_empty_form()


# Alternative approach: ids supplied separately and pytest.param is not used
@pytest.mark.regression
@pytest.mark.only_browser("webkit")
@pytest.mark.parametrize(
    ("changes", "alert"),
    [
        ({"price": "0"}, _PRICE_TOO_LOW),
        ({"price": "-5"}, _PRICE_TOO_LOW),
        ({"price": str(MAX_PRICE + 1)}, _PRICE_TOO_HIGH),
        ({"price": ""}, _PRICE_TOO_LOW),
        ({"number": TOO_LONG_ROOM_NUMBER}, _NUMBER_TOO_LONG),
        ({"number": ROOM_NUMBER_WITH_SPACE}, _NUMBER_BAD_PATTERN),
        ({"number": "   "}, _NUMBER_BAD_PATTERN),
        ({"number": f" {unique_room_number(length=4)} "}, _NUMBER_BAD_PATTERN),
        ({"max_guests": "0"}, _MAX_GUESTS_TOO_LOW),
        ({"max_guests": "7"}, _MAX_GUESTS_TOO_HIGH),
        (
            {"description": "x" * (MAX_DESCRIPTION_LENGTH + 1)},
            _DESCRIPTION_TOO_LONG,
        ),
    ],
    ids=[
        "price-zero",
        "price-negative",
        "price-above-maximum",
        "price-empty",
        "number-too-long",
        "number-with-space",
        "number-only-spaces",
        "number-with-surrounding-spaces",
        "max-guests-zero",
        "max-guests-seven",
        "description-too-long",
    ],
)
def test_invalid_room_is_rejected_and_input_is_kept(
    rooms_page: RoomsPage,
    created_room_numbers: list[str],
    changes: dict[str, str],
    alert: str,
) -> None:
    """
    Test that an invalid value shows an error, keeps the typed input and adds no room
    """

    # Given
    room: RoomForm = replace(RoomBuilder().build_form(), **changes)
    # a regression would create the room, so it must be cleaned up
    created_room_numbers.append(room.number)

    # When
    rooms_page.add_room(room)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_error(alert)
    expect(rooms_page.status).to_be_empty()
    RoomFormAssertions(rooms_page.form).has_values(room)
    rooms.has_no_room_row(room.number)


@pytest.mark.only_browser("chromium")
@pytest.mark.regression
def test_duplicate_room_number_is_rejected(
    existing_room: RoomResponse,
    rooms_page: RoomsPage,
) -> None:
    """
    Test that adding a room with an existing number shows an error and keeps the input
    """

    # Given
    duplicate: RoomForm = RoomBuilder().with_number(existing_room.number).build_form()

    # When
    rooms_page.add_room(duplicate)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_error(_MESSAGE_ROOM_EXISTS.format(number=existing_room.number))
    expect(rooms_page.status).to_be_empty()
    RoomFormAssertions(rooms_page.form).has_values(duplicate)
    expect(rooms_page.get_row(existing_room.number)).to_have_count(1)


@pytest.mark.only_browser("chromium")
@pytest.mark.smoke
def test_edit_dialog_opens_prefilled(
    detailed_room: RoomResponse,
    rooms_page: RoomsPage,
) -> None:
    """
    Test that "Edit" opens a dialog with the room's values and focus in the Number field
    """

    # When
    rooms_page.open_editor(detailed_room.number)

    # Then
    dialog: EditRoomDialog = rooms_page.edit_dialog
    expect(dialog.root).to_be_visible()
    expect(dialog.number_input).to_be_focused()
    RoomFormAssertions(dialog).has_values(
        RoomBuilder.from_room(detailed_room).build_form(),
    )
    expect(dialog.save_button).to_be_visible()
    expect(dialog.cancel_button).to_be_visible()


@pytest.mark.only_browser("chromium")
@pytest.mark.smoke
def test_saved_edit_updates_the_row(
    detailed_room: RoomResponse,
    rooms_page: RoomsPage,
) -> None:
    """
    Test that saving an edit closes the dialog, shows the new values and focuses the
    Edit button
    """

    # Given
    changed: RoomForm = (
        RoomBuilder.from_room(detailed_room)
        .with_type(RoomType.FAMILY)
        .with_price(260)
        .with_accessible(False)
        .with_amenities(Amenity.TV, Amenity.SEA_VIEW)
        .build_form()
    )

    # When
    rooms_page.edit_room(detailed_room.number, changed)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    expect(rooms_page.edit_dialog.root).to_have_count(0)
    rooms.has_status(_MESSAGE_ROOM_UPDATED.format(number=detailed_room.number))
    rooms.has_room_row(changed)
    expect(rooms_page.get_edit_button(detailed_room.number)).to_be_focused()


@pytest.mark.only_browser("chromium")
@pytest.mark.smoke
def test_delete_room(existing_room: RoomResponse, rooms_page: RoomsPage) -> None:
    """
    Test that accepting the confirmation deletes the room and moves focus to the add
    form
    """

    # When
    confirmation: str = rooms_page.delete_room(existing_room.number)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    assert confirmation == _CONFIRM_DELETE.format(number=existing_room.number)
    rooms.has_status(_MESSAGE_ROOM_DELETED.format(number=existing_room.number))
    rooms.has_no_room_row(existing_room.number)
    expect(rooms_page.form.number_input).to_be_focused()


@pytest.mark.only_browser("chromium")
@pytest.mark.regression
@pytest.mark.usefixtures("booked_room")
def test_room_with_booking_cannot_be_deleted(
    existing_room: RoomResponse,
    rooms_page: RoomsPage,
) -> None:
    """
    Test that deleting a room with a booking shows an error and keeps the room
    """

    # When
    rooms_page.delete_room(existing_room.number)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_error(_ERROR_ROOM_HAS_BOOKINGS)
    expect(rooms_page.get_row(existing_room.number)).to_have_count(1)


@pytest.mark.only_browser("chromium")
@pytest.mark.regression
def test_room_can_be_deleted_after_its_booking_is_deleted(
    booked_room: BookingResponse,
    existing_room: RoomResponse,
    rooms_page: RoomsPage,
    api_request: APIRequestContext,
    auth_token: str,
) -> None:
    """
    Test that a room blocked by a booking can be deleted once the booking is gone
    """

    # When
    rooms_page.delete_room(existing_room.number)
    DeleteBookingClient(api_request).delete_booking(booked_room.id, auth_token)
    rooms_page.delete_room(existing_room.number)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_status(_MESSAGE_ROOM_DELETED.format(number=existing_room.number))
    expect(rooms_page.error).to_be_empty()
    rooms.has_no_room_row(existing_room.number)


@pytest.mark.only_browser("chromium")
@pytest.mark.regression
def test_receptionist_sees_rooms_read_only(
    receptionist: UserRequest,
    existing_room: RoomResponse,
    login_page: LoginPage,
) -> None:
    """
    Test that a receptionist sees the room in a table without the add form and the
    Actions column
    """

    # When
    login_page.login(receptionist.username, receptionist.password)
    rooms_page: RoomsPage = RoomsPage(login_page.page)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    # the staff links appear only after the server has said who is signed in
    header: PrivateHeaderAssertions = PrivateHeaderAssertions(rooms_page.header)
    header.has_current_user(receptionist.username, _RECEPTIONIST_ROLE_LABEL)
    rooms.has_read_only_room_row(RoomBuilder.from_room(existing_room).build_form())
    rooms.has_read_only_view()
    expect(rooms_page.header.bookings_link).to_be_visible()
    expect(rooms_page.header.users_link).to_be_hidden()


@pytest.mark.only_browser("chromium")
@pytest.mark.regression
def test_room_number_is_unique_ignoring_letter_case_when_adding(
    existing_room: RoomResponse,
    rooms_page: RoomsPage,
) -> None:
    """
    Test that adding a number that differs only in letter case is rejected like an
    exact duplicate
    """

    # Given
    variant: RoomForm = RoomBuilder().with_number(existing_room.number.swapcase()).build_form()

    # When
    rooms_page.add_room(variant)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_error(_MESSAGE_ROOM_EXISTS.format(number=variant.number))
    rooms.has_no_room_row(variant.number)
    RoomFormAssertions(rooms_page.form).has_values(variant)


@pytest.mark.only_browser("chromium")
@pytest.mark.regression
def test_renaming_a_room_to_another_numbers_case_variant_is_rejected(
    existing_room: RoomResponse,
    other_room: RoomResponse,
    rooms_page: RoomsPage,
) -> None:
    """
    Test that renaming a room to a letter-case variant of another room's number is
    rejected
    """

    # Given
    variant: str = other_room.number.swapcase()

    # When
    rooms_page.edit_room(
        existing_room.number,
        RoomBuilder.from_room(existing_room).with_number(variant).build_form(),
    )

    # Then
    expect(rooms_page.edit_dialog.root).to_be_visible()
    expect(rooms_page.edit_dialog.error).to_have_text(
        _MESSAGE_ROOM_EXISTS.format(number=variant),
    )
    RoomsPageAssertions(rooms_page).has_room_row(
        RoomBuilder.from_room(existing_room).build_form(),
    )


@pytest.mark.only_browser("chromium")
@pytest.mark.regression
def test_room_can_be_renamed_to_its_own_number_in_another_letter_case(
    existing_room: RoomResponse,
    rooms_page: RoomsPage,
) -> None:
    """
    Test that a room does not clash with itself, so a case-only rename is saved
    """

    # Given
    renamed: RoomForm = (
        RoomBuilder.from_room(existing_room)
        .with_number(existing_room.number.swapcase())
        .build_form()
    )

    # When
    rooms_page.edit_room(existing_room.number, renamed)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_status(_MESSAGE_ROOM_UPDATED.format(number=renamed.number))
    rooms.has_room_row(renamed)
