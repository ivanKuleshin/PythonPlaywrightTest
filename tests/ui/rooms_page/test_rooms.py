"""UI tests for the rooms page."""

from dataclasses import replace

import pytest
from playwright.sync_api import APIRequestContext, Route, expect

from api.clients.booking_client import BookingClient
from api.constants.endpoints import Endpoints
from api.models.requests.create_room_request import CreateRoomRequest
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from api.steps.room_steps_api import RoomStepsApi
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.header_assertions import PrivateHeaderAssertions
from assertions.receptionist_rooms_page_assertions import ReceptionistRoomsPageAssertions
from assertions.room_form_assertions import RoomFormAssertions
from constants.room_constants import (
    CONFIRM_DELETE_ROOM,
    MAX_DESCRIPTION_LENGTH,
    MAX_NUMBER_LENGTH,
    MAX_PRICE,
    MESSAGE_ROOM_ADDED,
    MESSAGE_ROOM_DELETED,
    MESSAGE_ROOM_EXISTS,
    MESSAGE_ROOM_UPDATED,
    PRICE_TOO_LOW,
    ROOM_NUMBER_WITH_SPACE,
    TOO_LONG_ROOM_NUMBER,
    WINDOW_OUT_OF_ORDER,
)
from constants.user_constants import RECEPTIONIST_ROLE_LABEL
from data_builders.api.room_builder_api import RoomBuilderApi
from data_builders.base.base_builder import unique_room_number
from data_builders.ui.room_builder_ui import RoomBuilderUi
from data_builders.ui.room_row_builder_ui import RoomRowBuilderUi
from models.user_model import UserModel
from pages.components.edit_room_dialog import EditRoomDialog
from pages.models.room_form_model import Amenity, RoomForm, RoomType
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage

_ERROR_ROOM_HAS_BOOKINGS: str = "room has bookings"
_PRICE_TOO_HIGH: str = f"Price: Input should be less than or equal to {MAX_PRICE}"
_NUMBER_TOO_LONG: str = f"Number: String should have at most {MAX_NUMBER_LENGTH} characters"
_NUMBER_BAD_PATTERN: str = "Number: String should match pattern '^[A-Za-z0-9-]+$'"
_MAX_GUESTS_TOO_LOW: str = "Max guests: Input should be greater than or equal to 1"
_MAX_GUESTS_TOO_HIGH: str = "Max guests: Input should be less than or equal to 6"
_DESCRIPTION_TOO_LONG: str = (
    f"Description: String should have at most {MAX_DESCRIPTION_LENGTH} characters"
)


@pytest.fixture
def api_detailed_room(room_steps_api: RoomStepsApi) -> RoomResponse:
    """
    Create a room through the API with every field set to a non-default value
    """

    request: CreateRoomRequest = (
        RoomBuilderApi()
        .with_type(RoomType.SUITE)
        .with_price(250)
        .with_accessible(True)
        .with_description("Test room")
        .with_max_guests(4)
        .with_amenities(Amenity.WIFI, Amenity.SEA_VIEW)
        .with_availability("2030-06-10", "2030-06-20")
        .build()
    )
    return room_steps_api.create_room(request)


@pytest.mark.smoke
def test_rooms_page_shows_main_elements_on_start(
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that the freshly opened rooms page shows an empty add-room form and no messages
    """

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_empty_form()
    rooms.has_no_messages()


@pytest.mark.smoke
def test_add_room_and_reset_form(
    api_admin_rooms_page: AdminRoomsPage,
    room_steps_api: RoomStepsApi,
) -> None:
    """
    Test that an added room shows in the table and the form is cleared
    """

    # Given
    room: RoomForm = RoomBuilderUi().build()
    room_steps_api.track_room(room.number)

    # When
    api_admin_rooms_page.add_room(room)

    # Then
    expect(api_admin_rooms_page.error).to_be_empty()

    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_status(MESSAGE_ROOM_ADDED.format(number=room.number))
    rooms.has_room_row(RoomRowBuilderUi(room).build())
    rooms.has_empty_form()


@pytest.mark.regression
@pytest.mark.parametrize(
    ("changes", "alert"),
    [
        pytest.param(
            {"price": "0"},
            PRICE_TOO_LOW,
            id="price-zero",
        ),
        pytest.param(
            {"price": "-5"},
            PRICE_TOO_LOW,
            id="price-negative",
        ),
        pytest.param(
            {"price": str(MAX_PRICE + 1)},
            _PRICE_TOO_HIGH,
            id="price-above-maximum",
        ),
        pytest.param(
            {"price": ""},
            PRICE_TOO_LOW,
            id="price-empty",
        ),
        pytest.param(
            {"number": TOO_LONG_ROOM_NUMBER},
            _NUMBER_TOO_LONG,
            id="number-too-long",
        ),
        pytest.param(
            {"number": ROOM_NUMBER_WITH_SPACE},
            _NUMBER_BAD_PATTERN,
            id="number-with-space",
        ),
        pytest.param(
            {"number": "   "},
            _NUMBER_BAD_PATTERN,
            id="number-only-spaces",
        ),
        pytest.param(
            {"number": f" {unique_room_number(length=4)} "},
            _NUMBER_BAD_PATTERN,
            id="number-with-surrounding-spaces",
        ),
        pytest.param(
            {"max_guests": "0"},
            _MAX_GUESTS_TOO_LOW,
            id="max-guests-zero",
        ),
        pytest.param(
            {"max_guests": "7"},
            _MAX_GUESTS_TOO_HIGH,
            id="max-guests-seven",
        ),
        pytest.param(
            {"description": "x" * (MAX_DESCRIPTION_LENGTH + 1)},
            _DESCRIPTION_TOO_LONG,
            id="description-too-long",
        ),
        pytest.param(
            {"available_from": "2030-06-20", "available_to": "2030-06-10"},
            WINDOW_OUT_OF_ORDER,
            id="window-reversed",
        ),
        pytest.param(
            {"available_from": "2030-06-10", "available_to": "2030-06-10"},
            WINDOW_OUT_OF_ORDER,
            id="window-same-day",
        ),
    ],
)
def test_invalid_room_is_rejected_and_input_is_kept(
    api_admin_rooms_page: AdminRoomsPage,
    room_steps_api: RoomStepsApi,
    changes: dict[str, str],
    alert: str,
) -> None:
    """
    Test that an invalid value shows an error, keeps the typed input and adds no room
    """

    # Given
    room: RoomForm = replace(RoomBuilderUi().build(), **changes)
    # a regression would create the room, so it must be cleaned up
    room_steps_api.track_room(room.number)

    # When
    api_admin_rooms_page.add_room(room)

    # Then
    expect(api_admin_rooms_page.status).to_be_empty()

    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_error(alert)
    RoomFormAssertions(api_admin_rooms_page.form).has_values(room)
    rooms.has_no_room_row(room.number)


@pytest.mark.regression
def test_duplicate_room_number_is_rejected(
    api_room: RoomResponse,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that adding a room with an existing number shows an error and keeps the input
    """

    # Given
    duplicate: RoomForm = RoomBuilderUi().with_number(api_room.number).build()

    # When
    api_admin_rooms_page.add_room(duplicate)

    # Then
    expect(api_admin_rooms_page.status).to_be_empty()
    expect(api_admin_rooms_page.get_row(api_room.number)).to_have_count(1)

    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_error(MESSAGE_ROOM_EXISTS.format(number=api_room.number))
    RoomFormAssertions(api_admin_rooms_page.form).has_values(duplicate)


@pytest.mark.smoke
def test_edit_dialog_opens_prefilled(
    api_detailed_room: RoomResponse,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that "Edit" opens a dialog with the room's values and focus in the Number field
    """

    # When
    api_admin_rooms_page.open_editor(api_detailed_room.number)

    # Then
    dialog: EditRoomDialog = api_admin_rooms_page.edit_dialog
    expect(dialog.root).to_be_visible()
    expect(dialog.number_input).to_be_focused()
    RoomFormAssertions(dialog).has_values(
        RoomBuilderUi.from_room(api_detailed_room).build(),
    )
    expect(dialog.save_button).to_be_visible()
    expect(dialog.cancel_button).to_be_visible()


@pytest.mark.smoke
def test_saved_edit_updates_the_row(
    api_detailed_room: RoomResponse,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that saving an edit closes the dialog, shows the new values and focuses the
    Edit button
    """

    # Given
    changed: RoomForm = (
        RoomBuilderUi.from_room(api_detailed_room)
        .with_type(RoomType.FAMILY)
        .with_price(260)
        .with_accessible(False)
        .with_amenities(Amenity.TV, Amenity.SEA_VIEW)
        .build()
    )

    # When
    api_admin_rooms_page.edit_room(api_detailed_room.number, changed)

    # Then
    expect(api_admin_rooms_page.edit_dialog.root).to_have_count(0)
    expect(
        api_admin_rooms_page.get_edit_button(api_detailed_room.number),
    ).to_be_focused()

    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_status(MESSAGE_ROOM_UPDATED.format(number=api_detailed_room.number))
    rooms.has_room_row(RoomRowBuilderUi(changed).build())


@pytest.mark.regression
def test_saved_accessibility_edit_updates_the_row(
    api_detailed_room: RoomResponse,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that the row reflects an Accessible-only edit after the update message
    """

    # Given
    rooms_page: AdminRoomsPageAssertions = AdminRoomsPageAssertions(
        api_admin_rooms_page,
    )
    original: RoomForm = RoomBuilderUi.from_room(api_detailed_room).build()
    rooms_page.has_room_row(RoomRowBuilderUi(original).build())
    changed: RoomForm = RoomBuilderUi.from_room(api_detailed_room).with_accessible(False).build()

    # When
    api_admin_rooms_page.edit_room(api_detailed_room.number, changed)

    # Then
    rooms_page.has_status(MESSAGE_ROOM_UPDATED.format(number=api_detailed_room.number))
    rooms_page.has_room_row(RoomRowBuilderUi(changed).build())


@pytest.mark.smoke
def test_delete_room(
    api_room: RoomResponse,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that accepting the confirmation deletes the room and moves focus to the add
    form
    """

    # When
    confirmation: str = api_admin_rooms_page.delete_room(api_room.number)

    # Then
    assert confirmation == CONFIRM_DELETE_ROOM.format(number=api_room.number)
    expect(api_admin_rooms_page.form.number_input).to_be_focused()

    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_status(MESSAGE_ROOM_DELETED.format(number=api_room.number))
    rooms.has_no_room_row(api_room.number)


@pytest.mark.regression
@pytest.mark.usefixtures("api_booking")
def test_room_with_booking_cannot_be_deleted(
    api_room: RoomResponse,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that deleting a room with a booking shows an error and keeps the room
    """

    # When
    api_admin_rooms_page.delete_room(api_room.number, expected_status=409)

    # Then
    expect(api_admin_rooms_page.get_row(api_room.number)).to_have_count(1)

    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_error(_ERROR_ROOM_HAS_BOOKINGS)


@pytest.mark.regression
def test_room_can_be_deleted_after_its_booking_is_deleted(
    api_booking: BookingResponse,
    api_room: RoomResponse,
    api_admin_rooms_page: AdminRoomsPage,
    api_request: APIRequestContext,
    auth_token: str,
) -> None:
    """
    Test that a room blocked by a booking can be deleted once the booking is gone
    """

    # When
    api_admin_rooms_page.delete_room(api_room.number, expected_status=409)
    BookingClient(api_request).delete_booking(api_booking.id, auth_token)
    api_admin_rooms_page.delete_room(api_room.number)

    # Then
    expect(api_admin_rooms_page.error).to_be_empty()

    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_status(MESSAGE_ROOM_DELETED.format(number=api_room.number))
    rooms.has_no_room_row(api_room.number)


@pytest.mark.regression
def test_receptionist_sees_rooms_read_only(
    api_receptionist: UserModel,
    api_room: RoomResponse,
    api_receptionist_rooms_page: ReceptionistRoomsPage,
) -> None:
    """
    Test that a receptionist sees the room in a table without the add form and the
    Actions column
    """

    # Then
    header: PrivateHeaderAssertions = PrivateHeaderAssertions(
        api_receptionist_rooms_page.header,
    )
    header.has_current_user(api_receptionist.username, RECEPTIONIST_ROLE_LABEL)
    header.has_bookings_link_only()

    rooms: ReceptionistRoomsPageAssertions = ReceptionistRoomsPageAssertions(
        api_receptionist_rooms_page,
    )
    rooms.has_read_only_view()
    rooms.has_read_only_room_row(
        RoomRowBuilderUi(
            RoomBuilderUi.from_room(api_room).build(),
        )
        .with_read_only()
        .build(),
    )


@pytest.mark.regression
def test_room_number_is_unique_ignoring_letter_case_when_adding(
    api_room: RoomResponse,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that adding a number that differs only in letter case is rejected like an
    exact duplicate
    """

    # Given
    """
    Example of mocking the GET /api/rooms response using Playwright's route interception
    """

    def _mock_empty_room_list(route: Route) -> None:
        # POST shares the URL and must reach the app, which rejects the duplicate
        if route.request.method == "GET":
            route.fulfill(json=[])
        else:
            route.continue_()

    api_admin_rooms_page.page.route(Endpoints.ROOMS, _mock_empty_room_list)
    api_admin_rooms_page.reload()
    variant: RoomForm = RoomBuilderUi().with_number(api_room.number.swapcase()).build()

    # When
    api_admin_rooms_page.add_room(variant)

    # Then
    rooms_assertions: AdminRoomsPageAssertions = AdminRoomsPageAssertions(
        api_admin_rooms_page,
    )
    rooms_assertions.has_error(MESSAGE_ROOM_EXISTS.format(number=variant.number))
    rooms_assertions.has_no_room_row(variant.number)
    RoomFormAssertions(api_admin_rooms_page.form).has_values(variant)

    assert len(api_admin_rooms_page.get_all_row_models()) == 0


@pytest.mark.regression
def test_renaming_a_room_to_another_numbers_case_variant_is_rejected(
    api_room: RoomResponse,
    room_steps_api: RoomStepsApi,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that renaming a room to a letter-case variant of another room's number is
    rejected
    """

    # Given
    other_room: RoomResponse = room_steps_api.create_room()
    variant: str = other_room.number.swapcase()

    # When
    api_admin_rooms_page.edit_room(
        api_room.number,
        RoomBuilderUi.from_room(api_room).with_number(variant).build(),
    )

    # Then
    expect(api_admin_rooms_page.edit_dialog.root).to_be_visible()
    expect(api_admin_rooms_page.edit_dialog.error).to_have_text(
        MESSAGE_ROOM_EXISTS.format(number=variant),
    )
    AdminRoomsPageAssertions(api_admin_rooms_page).has_room_row(
        RoomRowBuilderUi(RoomBuilderUi.from_room(api_room).build()).build(),
    )


@pytest.mark.regression
def test_room_can_be_renamed_to_its_own_number_in_another_letter_case(
    api_room: RoomResponse,
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that a room does not clash with itself, so a case-only rename is saved
    """

    # Given
    renamed: RoomForm = (
        RoomBuilderUi.from_room(api_room)
        .with_number(
            api_room.number.swapcase(),
        )
        .build()
    )

    # When
    api_admin_rooms_page.edit_room(api_room.number, renamed)

    # Then
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_status(MESSAGE_ROOM_UPDATED.format(number=renamed.number))
    rooms.has_room_row(RoomRowBuilderUi(renamed).build())
