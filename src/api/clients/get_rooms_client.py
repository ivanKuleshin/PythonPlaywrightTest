"""Client for GET /api/rooms."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.responses.room_response import RoomResponse


class GetRoomsClient(BaseClient):
    """
    List all rooms (public endpoint)
    """

    def get_rooms(self) -> list[RoomResponse]:
        """
        Call GET /api/rooms and return the validated rooms
        """

        response: APIResponse = self._check(self._request.get(Endpoints.ROOMS))
        return [RoomResponse.model_validate(room) for room in response.json()]
