"""Room data fixtures."""

import contextlib
from collections.abc import Callable, Iterator

import pytest
from playwright.sync_api import APIRequestContext

from api.clients.create_room_client import CreateRoomClient
from api.clients.delete_room_client import DeleteRoomClient
from api.clients.get_room_by_number_client import GetRoomByNumberClient
from api.constants.exceptions import NotFound, ValidationFailed
from api.models.requests.create_room_request import CreateRoomRequest
from api.models.responses.room_response import RoomResponse
from data_builders.room_builder import RoomBuilder

type CreateRoom = Callable[[CreateRoomRequest], RoomResponse]


@pytest.fixture
def created_room_numbers(api_request: APIRequestContext, auth_token: str) -> Iterator[list[str]]:
    """
    Collect the numbers of rooms a test creates through the UI and delete them afterwards
    """

    numbers: list[str] = []

    yield numbers

    for number in numbers:
        # a number that is not valid at all (such as spaces) is rejected with 422: nothing to delete
        with contextlib.suppress(NotFound, ValidationFailed):
            room: RoomResponse = GetRoomByNumberClient(api_request).get_room(number)
            DeleteRoomClient(api_request).delete_room(room.id, auth_token)


@pytest.fixture
def api_create_room(
    api_request: APIRequestContext, auth_token: str, created_room_numbers: list[str]
) -> CreateRoom:
    """
    Return a function that creates a room through the API and registers it for cleanup.

    An admin page that is already open does not show the new room until it is reloaded.
    """

    def _create(request: CreateRoomRequest) -> RoomResponse:
        room: RoomResponse = CreateRoomClient(api_request).create_room(request, auth_token)
        created_room_numbers.append(room.number)
        return room

    return _create


@pytest.fixture
def api_room(api_create_room: CreateRoom) -> RoomResponse:
    """
    Create a room through the API; it is deleted after the test unless the test deleted it
    """

    return api_create_room(RoomBuilder().build_request())
