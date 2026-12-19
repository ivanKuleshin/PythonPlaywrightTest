"""Medium-priority add-room UI tests."""

from collections.abc import Iterator
from urllib.parse import urljoin

import pytest
from playwright.sync_api import Dialog, Request, Route, expect

from api.constants.endpoints import Endpoints
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from data_builders.room_builder import RoomBuilder, build_room_row
from data_builders.room_constants import (
    MAX_DESCRIPTION_LENGTH,
    MAX_GUESTS_RANGE,
    MAX_PRICE,
    MIN_PRICE,
)
from pages.models.room_form_model import Amenity, RoomForm, RoomType
from pages.private.rooms_page import RoomsPage

_MESSAGE_ROOM_ADDED: str = "Room {number} added"
_SPECIAL_DESCRIPTION: str = "O'Brien <b>x</b> <img src=x onerror=alert(1)> 😀 Номер"


@pytest.fixture
def held_room_creations(rooms_page: RoomsPage) -> Iterator[tuple[list[Request], list[Route]]]:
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

    rooms_page.page.on("request", record)
    rooms_page.page.route(url, hold)
    try:
        yield requests, pending
    finally:
        rooms_page.page.remove_listener("request", record)
        rooms_page.page.unroute(url, hold)
        for route in pending:
            route.abort()


@pytest.mark.regression
def test_add_room_with_required_fields_uses_defaults(
    rooms_page: RoomsPage, created_room_numbers: list[str]
) -> None:
    """
    Test that entering only the number and price leaves the other fields at their defaults
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    created_room_numbers.append(room.number)

    # When
    rooms_page.form.number_input.fill(room.number)
    rooms_page.form.price_input.fill(room.price)
    rooms_page.add_button.click()

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_status(_MESSAGE_ROOM_ADDED.format(number=room.number))
    expect(rooms_page.error).to_be_empty()
    rooms.has_room_row(build_room_row(room))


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
    rooms_page: RoomsPage,
    created_room_numbers: list[str],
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
        RoomBuilder()
        .with_type(room_type)
        .with_price(price)
        .with_max_guests(max_guests)
        .with_description("x" * description_length)
        .build_form()
    )
    created_room_numbers.append(room.number)

    # When
    rooms_page.add_room(room)

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_status(_MESSAGE_ROOM_ADDED.format(number=room.number))
    expect(rooms_page.error).to_be_empty()
    rooms.has_room_row(build_room_row(room))


@pytest.mark.regression
def test_maximum_length_description_is_preserved(
    rooms_page: RoomsPage, created_room_numbers: list[str]
) -> None:
    """
    Test that a maximum-length description can be read back after adding a room
    """

    # Given
    room: RoomForm = RoomBuilder().with_description("x" * MAX_DESCRIPTION_LENGTH).build_form()
    created_room_numbers.append(room.number)
    rooms_page.add_room(room)
    RoomsPageAssertions(rooms_page).has_status(_MESSAGE_ROOM_ADDED.format(number=room.number))

    # When
    rooms_page.open_editor(room.number)

    # Then
    expect(rooms_page.edit_dialog.description_input).to_have_value(room.description)


@pytest.mark.regression
def test_empty_room_form_shows_validation_errors(rooms_page: RoomsPage) -> None:
    """
    Test that submitting the untouched form reports both required fields
    """

    # Given
    error: str = (
        "Number: String should have at least 1 character; Price: Input should be greater than 0"
    )

    # When
    rooms_page.add_button.click()

    # Then
    RoomsPageAssertions(rooms_page).has_error(error)
    expect(rooms_page.status).to_be_empty()


@pytest.mark.regression
def test_room_description_markup_remains_text(
    rooms_page: RoomsPage, created_room_numbers: list[str]
) -> None:
    """
    Test that special characters and markup are retained without opening a browser alert
    """

    # Given
    room: RoomForm = (
        RoomBuilder().with_price(50).with_description(_SPECIAL_DESCRIPTION).build_form()
    )
    created_room_numbers.append(room.number)
    dialogs: list[str] = []

    def dismiss_dialog(dialog: Dialog) -> None:
        dialogs.append(dialog.message)
        dialog.dismiss()

    rooms_page.page.on("dialog", dismiss_dialog)
    rooms_page.add_room(room)
    RoomsPageAssertions(rooms_page).has_status(_MESSAGE_ROOM_ADDED.format(number=room.number))

    # When
    rooms_page.open_editor(room.number)

    # Then
    expect(rooms_page.edit_dialog.description_input).to_have_value(_SPECIAL_DESCRIPTION)
    assert dialogs == []


@pytest.mark.regression
def test_added_room_and_amenities_survive_reload(
    rooms_page: RoomsPage, created_room_numbers: list[str]
) -> None:
    """
    Test that an added room and all its amenities remain in the table after reload
    """

    # Given
    room: RoomForm = RoomBuilder().with_price(75).with_amenities(*Amenity).build_form()
    created_room_numbers.append(room.number)
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms_page.add_room(room)
    rooms.has_status(_MESSAGE_ROOM_ADDED.format(number=room.number))
    rooms.has_room_row(build_room_row(room))

    # When
    rooms_page.page.reload()

    # Then
    rooms.has_room_row(build_room_row(room))


@pytest.mark.regression
def test_double_click_adds_one_room(
    rooms_page: RoomsPage,
    created_room_numbers: list[str],
    held_room_creations: tuple[list[Request], list[Route]],
) -> None:
    """
    Test that a double click sends one request while the first submission is in progress
    """

    # Given
    room: RoomForm = RoomBuilder().with_price(10).build_form()
    created_room_numbers.append(room.number)
    rooms_page.form.fill(room)
    requests: list[Request] = held_room_creations[0]
    pending: list[Route] = held_room_creations[1]

    # When
    with rooms_page.page.expect_request(
        lambda request: (
            request.method == "POST" and request.url == urljoin(settings.base_url, Endpoints.ROOMS)
        )
    ):
        rooms_page.add_button.dblclick()
    pending.pop(0).continue_()

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_status(_MESSAGE_ROOM_ADDED.format(number=room.number))
    assert len(requests) == 1
    expect(rooms_page.error).to_be_empty()
    expect(rooms_page.get_row(room.number)).to_have_count(1)
    expect(rooms_page.add_button).to_be_enabled()
