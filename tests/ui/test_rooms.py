"""UI tests for the rooms page."""

from dataclasses import replace

import pytest
from playwright.sync_api import APIRequestContext, expect

from api.clients.delete_booking_client import DeleteBookingClient
from api.models.requests.create_user_request import CreateUserRequest
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.header_assertions import PrivateHeaderAssertions
from assertions.receptionist_rooms_page_assertions import ReceptionistRoomsPageAssertions
from assertions.room_form_assertions import RoomFormAssertions
from data_builders.room_builder import RoomBuilder, build_room_row, unique_room_number
from data_builders.room_constants import (
    MAX_DESCRIPTION_LENGTH,
    MAX_NUMBER_LENGTH,
    MAX_PRICE,
    PRICE_TOO_LOW,
    ROOM_NUMBER_WITH_SPACE,
    TOO_LONG_ROOM_NUMBER,
)
from data_builders.user_builder import RECEPTIONIST_ROLE_LABEL
from pages.components.edit_room_dialog import EditRoomDialog
from pages.models.room_form_model import Amenity, RoomForm, RoomType
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage

_MESSAGE_ROOM_ADDED: str = "Room {number} added"
_MESSAGE_ROOM_UPDATED: str = "Room {number} updated"
_MESSAGE_ROOM_DELETED: str = "Room {number} deleted"
_MESSAGE_ROOM_EXISTS: str = "room {number} already exists"
_CONFIRM_DELETE: str = "Delete room {number}?"
_ERROR_ROOM_HAS_BOOKINGS: str = "room has bookings"
_PRICE_TOO_HIGH: str = f"Price: Input should be less than or equal to {MAX_PRICE}"
_NUMBER_TOO_LONG: str = f"Number: String should have at most {MAX_NUMBER_LENGTH} characters"
_NUMBER_BAD_PATTERN: str = "Number: String should match pattern '^[A-Za-z0-9-]+$'"
_MAX_GUESTS_TOO_LOW: str = "Max guests: Input should be greater than or equal to 1"
_MAX_GUESTS_TOO_HIGH: str = "Max guests: Input should be less than or equal to 6"
_DESCRIPTION_TOO_LONG: str = (
    f"Description: String should have at most {MAX_DESCRIPTION_LENGTH} characters"
)


@pytest.mark.smoke
def test_rooms_page_shows_main_elements_on_start(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that the freshly opened rooms page shows the header, an empty add-room form
    and the table
    """

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_header()
    rooms.has_empty_form()
    rooms.has_no_messages()
    rooms.has_admin_view()


@pytest.mark.smoke
def test_add_room_and_reset_form(
    admin_rooms_page: AdminRoomsPage,
    created_room_numbers: list[str],
) -> None:
    """
    Test that an added room shows in the table and the form is cleared
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    created_room_numbers.append(room.number)

    # When
    admin_rooms_page.add_room(room)

    # Then
    expect(admin_rooms_page.error).to_be_empty()

    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_status(_MESSAGE_ROOM_ADDED.format(number=room.number))
    rooms.has_room_row(build_room_row(room))
    rooms.has_empty_form()


# Alternative approach: ids supplied separately and pytest.param is not used
# @pytest.mark.only_browser("webkit") - will run only on Safari browser if enabled
@pytest.mark.regression
@pytest.mark.parametrize(
    ("changes", "alert"),
    [
        ({"price": "0"}, PRICE_TOO_LOW),
        ({"price": "-5"}, PRICE_TOO_LOW),
        ({"price": str(MAX_PRICE + 1)}, _PRICE_TOO_HIGH),
        ({"price": ""}, PRICE_TOO_LOW),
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
    admin_rooms_page: AdminRoomsPage,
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
    admin_rooms_page.add_room(room)

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_error(alert)
    expect(admin_rooms_page.status).to_be_empty()
    RoomFormAssertions(admin_rooms_page.form).has_values(room)
    rooms.has_no_room_row(room.number)


@pytest.mark.regression
def test_duplicate_room_number_is_rejected(
    existing_room: RoomResponse,
    admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that adding a room with an existing number shows an error and keeps the input
    """

    # Given
    duplicate: RoomForm = RoomBuilder().with_number(existing_room.number).build_form()

    # When
    admin_rooms_page.add_room(duplicate)

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_error(_MESSAGE_ROOM_EXISTS.format(number=existing_room.number))
    expect(admin_rooms_page.status).to_be_empty()
    RoomFormAssertions(admin_rooms_page.form).has_values(duplicate)
    expect(admin_rooms_page.get_row(existing_room.number)).to_have_count(1)


@pytest.mark.smoke
def test_edit_dialog_opens_prefilled(
    detailed_room: RoomResponse,
    admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that "Edit" opens a dialog with the room's values and focus in the Number field
    """

    # When
    admin_rooms_page.open_editor(detailed_room.number)

    # Then
    dialog: EditRoomDialog = admin_rooms_page.edit_dialog
    expect(dialog.root).to_be_visible()
    expect(dialog.number_input).to_be_focused()
    RoomFormAssertions(dialog).has_values(
        RoomBuilder.from_room(detailed_room).build_form(),
    )
    expect(dialog.save_button).to_be_visible()
    expect(dialog.cancel_button).to_be_visible()


@pytest.mark.smoke
def test_saved_edit_updates_the_row(
    detailed_room: RoomResponse,
    admin_rooms_page: AdminRoomsPage,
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
    admin_rooms_page.edit_room(detailed_room.number, changed)

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    expect(admin_rooms_page.edit_dialog.root).to_have_count(0)
    rooms.has_status(_MESSAGE_ROOM_UPDATED.format(number=detailed_room.number))
    rooms.has_room_row(build_room_row(changed))
    expect(admin_rooms_page.get_edit_button(detailed_room.number)).to_be_focused()


@pytest.mark.smoke
def test_delete_room(existing_room: RoomResponse, admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that accepting the confirmation deletes the room and moves focus to the add
    form
    """

    # When
    confirmation: str = admin_rooms_page.delete_room(existing_room.number)

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    assert confirmation == _CONFIRM_DELETE.format(number=existing_room.number)
    rooms.has_status(_MESSAGE_ROOM_DELETED.format(number=existing_room.number))
    rooms.has_no_room_row(existing_room.number)
    expect(admin_rooms_page.form.number_input).to_be_focused()


@pytest.mark.regression
@pytest.mark.usefixtures("booked_room")
def test_room_with_booking_cannot_be_deleted(
    existing_room: RoomResponse,
    admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that deleting a room with a booking shows an error and keeps the room
    """

    # When
    admin_rooms_page.delete_room(existing_room.number, expected_status=409)

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_error(_ERROR_ROOM_HAS_BOOKINGS)
    expect(admin_rooms_page.get_row(existing_room.number)).to_have_count(1)


@pytest.mark.regression
def test_room_can_be_deleted_after_its_booking_is_deleted(
    booked_room: BookingResponse,
    existing_room: RoomResponse,
    admin_rooms_page: AdminRoomsPage,
    api_request: APIRequestContext,
    auth_token: str,
) -> None:
    """
    Test that a room blocked by a booking can be deleted once the booking is gone
    """

    # When
    admin_rooms_page.delete_room(existing_room.number, expected_status=409)
    DeleteBookingClient(api_request).delete_booking(booked_room.id, auth_token)
    admin_rooms_page.delete_room(existing_room.number)

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_status(_MESSAGE_ROOM_DELETED.format(number=existing_room.number))
    expect(admin_rooms_page.error).to_be_empty()
    rooms.has_no_room_row(existing_room.number)


@pytest.mark.regression
def test_receptionist_sees_rooms_read_only(
    receptionist: CreateUserRequest,
    existing_room: RoomResponse,
    receptionist_rooms_page: ReceptionistRoomsPage,
) -> None:
    """
    Test that a receptionist sees the room in a table without the add form and the
    Actions column
    """

    # Then
    header: PrivateHeaderAssertions = PrivateHeaderAssertions(receptionist_rooms_page.header)
    header.has_current_user(receptionist.username, RECEPTIONIST_ROLE_LABEL)
    header.has_bookings_link_only()

    rooms: ReceptionistRoomsPageAssertions = ReceptionistRoomsPageAssertions(
        receptionist_rooms_page
    )
    rooms.has_read_only_view()
    rooms.has_read_only_room_row(
        build_room_row(RoomBuilder.from_room(existing_room).build_form(), read_only=True)
    )


@pytest.mark.regression
def test_room_number_is_unique_ignoring_letter_case_when_adding(
    existing_room: RoomResponse,
    admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that adding a number that differs only in letter case is rejected like an
    exact duplicate
    """

    # Given
    variant: RoomForm = RoomBuilder().with_number(existing_room.number.swapcase()).build_form()

    # When
    admin_rooms_page.add_room(variant)

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_error(_MESSAGE_ROOM_EXISTS.format(number=variant.number))
    rooms.has_no_room_row(variant.number)
    RoomFormAssertions(admin_rooms_page.form).has_values(variant)


@pytest.mark.regression
def test_renaming_a_room_to_another_numbers_case_variant_is_rejected(
    existing_room: RoomResponse,
    other_room: RoomResponse,
    admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that renaming a room to a letter-case variant of another room's number is
    rejected
    """

    # Given
    variant: str = other_room.number.swapcase()

    # When
    admin_rooms_page.edit_room(
        existing_room.number,
        RoomBuilder.from_room(existing_room).with_number(variant).build_form(),
    )

    # Then
    expect(admin_rooms_page.edit_dialog.root).to_be_visible()
    expect(admin_rooms_page.edit_dialog.error).to_have_text(
        _MESSAGE_ROOM_EXISTS.format(number=variant),
    )
    AdminRoomsPageAssertions(admin_rooms_page).has_room_row(
        build_room_row(RoomBuilder.from_room(existing_room).build_form())
    )


@pytest.mark.regression
def test_room_can_be_renamed_to_its_own_number_in_another_letter_case(
    existing_room: RoomResponse,
    admin_rooms_page: AdminRoomsPage,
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
    admin_rooms_page.edit_room(existing_room.number, renamed)

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
    rooms.has_status(_MESSAGE_ROOM_UPDATED.format(number=renamed.number))
    rooms.has_room_row(build_room_row(renamed))
