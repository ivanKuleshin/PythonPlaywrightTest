"""Client for GET /api/rooms/by-number/{number}."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.responses.room_response import RoomResponse


class GetRoomByNumberClient(BaseClient):
    """
    Look a room up by its number (public endpoint, letter case ignored)
    """

    def get_room(self, number: str) -> RoomResponse:
        """
        Call GET /api/rooms/by-number/{number} and return the validated room

        Raises NotFound when there is no such room.
        """

        response: APIResponse = self._check(
            self._request.get(Endpoints.ROOM_BY_NUMBER.format(number=number))
        )
        return RoomResponse.model_validate(response.json())
