"""Client for /api/rooms."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.requests.create_room_request import CreateRoomRequest
from api.models.responses.room_response import RoomResponse


class RoomClient(BaseClient):
    """
    Rooms
    """

    def get_rooms(self) -> list[RoomResponse]:
        """
        Call GET /api/rooms and return the validated rooms
        """

        response: APIResponse = self._check(self._request.get(Endpoints.ROOMS))
        return [RoomResponse.model_validate(room) for room in response.json()]

    def get_room_by_number(self, number: str) -> RoomResponse:
        """
        Call GET /api/rooms/by-number/{number} and return the validated room

        Raises NotFound when there is no such room.
        """

        response: APIResponse = self._check(
            self._request.get(Endpoints.ROOM_BY_NUMBER.format(number=number))
        )
        return RoomResponse.model_validate(response.json())

    def create_room(self, room: CreateRoomRequest, token: str) -> RoomResponse:
        """
        Call POST /api/rooms and return the validated room

        Raises Conflict for a duplicate number and Unauthorized or Forbidden for a bad token.
        """

        response: APIResponse = self._check(
            self._request.post(
                Endpoints.ROOMS,
                data=room.model_dump(),
                headers={"Authorization": f"Bearer {token}"},
            )
        )
        return RoomResponse.model_validate(response.json())

    def delete_room(self, room_id: int, token: str) -> None:
        """
        Call DELETE /api/rooms/{id}

        Raises NotFound when the room is gone and Conflict when it still has bookings.
        """

        self._check(
            self._request.delete(
                Endpoints.ROOM.format(id=room_id),
                headers={"Authorization": f"Bearer {token}"},
            )
        )
