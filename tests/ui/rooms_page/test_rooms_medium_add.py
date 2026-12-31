"""Medium-priority add-room UI tests."""

from collections.abc import Iterator
from urllib.parse import urljoin

import pytest
from playwright.sync_api import Dialog, Request, Route, expect

from api.constants.endpoints import Endpoints
from api.steps.room_steps_api import RoomStepsApi
from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from config import settings
from constants.room_constants import (
    MAX_DESCRIPTION_LENGTH,
    MAX_GUESTS_RANGE,
    MAX_PRICE,
    MESSAGE_ROOM_ADDED,
    MIN_PRICE,
)
from data_builders.ui.room_builder_ui import RoomBuilderUi
from data_builders.ui.room_row_builder_ui import RoomRowBuilderUi
from pages.models.room_form_model import Amenity, RoomForm, RoomType
from pages.private.admin_rooms_page import AdminRoomsPage

_SPECIAL_DESCRIPTION: str = "O'Brien <b>x</b> <img src=x onerror=alert(1)> 😀 Номер"


@pytest.fixture
def held_room_creations(
    api_admin_rooms_page: AdminRoomsPage,
) -> Iterator[tuple[list[Request], list[Route]]]:
    """
    Hold room-creation requests until the test releases them, and record each request
    """

    url: str = urljoin(settings.base_url, Endpoints.ROOMS)
    requests: list[Request] = []
    pending: list[Route] = []

    def record(request: Request) -> None:
        if request.method == "POST" and request.url == url:
            requests.append(request)

    def hold(route: Route) -> None:
        if route.request.method == "POST":
            pending.append(route)
        else:
            route.continue_()

    api_admin_rooms_page.page.on("request", record)
    api_admin_rooms_page.page.route(url, hold)
    try:
        yield requests, pending
    finally:
        api_admin_rooms_page.page.remove_listener("request", record)
        api_admin_rooms_page.page.unroute(url, hold)
        for route in pending:
            route.abort()


@pytest.mark.regression
def test_add_room_with_required_fields_uses_defaults(
    api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
) -> None:
    """
    Test that entering only the number and price leaves the other fields at their defaults
    """

    # Given
    room: RoomForm = RoomBuilderUi().build()
    room_steps_api.track_room(room.number)

    # When
    api_admin_rooms_page.form.number_input.fill(room.number)
    api_admin_rooms_page.form.price_input.fill(room.price)
    api_admin_rooms_page.add_button.click()

    # Then
    expect(api_admin_rooms_page.error).to_be_empty()

    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_status(MESSAGE_ROOM_ADDED.format(number=room.number))
    rooms.has_room_row(RoomRowBuilderUi(room).build())


@pytest.mark.regression
@pytest.mark.parametrize(
    ("room_type", "price", "max_guests", "description_length"),
    [
        pytest.param(RoomType.SINGLE, MIN_PRICE, MAX_GUESTS_RANGE[0], 0, id="minimum"),
        pytest.param(
            RoomType.FAMILY,
            MAX_PRICE,
            MAX_GUESTS_RANGE[1],
            MAX_DESCRIPTION_LENGTH,
            id="maximum",
        ),
    ],
)
def test_add_room_at_field_limits(
    api_admin_rooms_page: AdminRoomsPage,
    room_steps_api: RoomStepsApi,
    room_type: RoomType,
    price: int,
    max_guests: int,
    description_length: int,
) -> None:
    """
    Test that rooms at the specified field boundaries can be added
    """

    # Given
    room: RoomForm = (
        RoomBuilderUi()
        .with_type(room_type)
        .with_price(price)
        .with_max_guests(max_guests)
        .with_description("x" * description_length)
        .build()
    )
    room_steps_api.track_room(room.number)

    # When
    api_admin_rooms_page.add_room(room)

    # Then
    expect(api_admin_rooms_page.error).to_be_empty()

    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    rooms.has_status(MESSAGE_ROOM_ADDED.format(number=room.number))
    rooms.has_room_row(RoomRowBuilderUi(room).build())


@pytest.mark.regression
def test_maximum_length_description_is_preserved(
    api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
) -> None:
    """
    Test that a maximum-length description can be read back after adding a room
    """

    # Given
    room: RoomForm = RoomBuilderUi().with_description("x" * MAX_DESCRIPTION_LENGTH).build()
    room_steps_api.track_room(room.number)
    api_admin_rooms_page.add_room(room)
    AdminRoomsPageAssertions(api_admin_rooms_page).has_status(
        MESSAGE_ROOM_ADDED.format(number=room.number)
    )

    # When
    api_admin_rooms_page.open_editor(room.number)

    # Then
    expect(api_admin_rooms_page.edit_dialog.description_input).to_have_value(room.description)


@pytest.mark.regression
def test_empty_room_form_shows_validation_errors(api_admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that submitting the untouched form reports both required fields
    """

    # Given
    error: str = (
        "Number: String should have at least 1 character; Price: Input should be greater than 0"
    )

    # When
    api_admin_rooms_page.add_button.click()

    # Then
    expect(api_admin_rooms_page.status).to_be_empty()

    AdminRoomsPageAssertions(api_admin_rooms_page).has_error(error)


@pytest.mark.regression
def test_room_description_special_characters_are_preserved(
    api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
) -> None:
    """
    Test that special characters and markup in the description are kept as text
    """

    # Given
    room: RoomForm = RoomBuilderUi().with_price(50).with_description(_SPECIAL_DESCRIPTION).build()
    room_steps_api.track_room(room.number)
    dialogs: list[str] = []

    def dismiss_dialog(dialog: Dialog) -> None:
        dialogs.append(dialog.message)
        dialog.dismiss()

    api_admin_rooms_page.page.on("dialog", dismiss_dialog)
    api_admin_rooms_page.add_room(room)
    AdminRoomsPageAssertions(api_admin_rooms_page).has_status(
        MESSAGE_ROOM_ADDED.format(number=room.number)
    )

    # When
    api_admin_rooms_page.open_editor(room.number)

    # Then
    expect(api_admin_rooms_page.edit_dialog.description_input).to_have_value(_SPECIAL_DESCRIPTION)
    assert dialogs == []


@pytest.mark.regression
def test_added_room_and_amenities_survive_reload(
    api_admin_rooms_page: AdminRoomsPage, room_steps_api: RoomStepsApi
) -> None:
    """
    Test that an added room and all its amenities remain in the table after reload
    """

    # Given
    room: RoomForm = RoomBuilderUi().with_price(75).with_amenities(*Amenity).build()
    room_steps_api.track_room(room.number)
    rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(api_admin_rooms_page)
    api_admin_rooms_page.add_room(room)
    rooms.has_status(MESSAGE_ROOM_ADDED.format(number=room.number))
    rooms.has_room_row(RoomRowBuilderUi(room).build())

    # When
    api_admin_rooms_page.page.reload()

    # Then
    rooms.has_room_row(RoomRowBuilderUi(room).build())


@pytest.mark.regression
def test_double_click_adds_one_room(
    api_admin_rooms_page: AdminRoomsPage,
    room_steps_api: RoomStepsApi,
    held_room_creations: tuple[list[Request], list[Route]],
) -> None:
    """
    Test that a double click sends one request while the first submission is in progress
    """

    # Given
    room: RoomForm = RoomBuilderUi().with_price(10).build()
    room_steps_api.track_room(room.number)
    api_admin_rooms_page.form.fill(room)
    requests: list[Request] = held_room_creations[0]
    pending: list[Route] = held_room_creations[1]

    # When
    with api_admin_rooms_page.page.expect_request(
        lambda request: (
            request.method == "POST" and request.url == urljoin(settings.base_url, Endpoints.ROOMS)
        )
    ):
        api_admin_rooms_page.add_button.dblclick()
    # The request event can come before the route handler; this check gives the handler time to run.
    expect(api_admin_rooms_page.add_button).to_be_disabled()
    pending.pop(0).continue_()

    # Then
    assert len(requests) == 1
    expect(api_admin_rooms_page.error).to_be_empty()
    expect(api_admin_rooms_page.get_row(room.number)).to_have_count(1)
    expect(api_admin_rooms_page.add_button).to_be_enabled()

    AdminRoomsPageAssertions(api_admin_rooms_page).has_status(
        MESSAGE_ROOM_ADDED.format(number=room.number)
    )
