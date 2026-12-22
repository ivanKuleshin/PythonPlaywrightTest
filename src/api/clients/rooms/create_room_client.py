"""Client for POST /api/rooms."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.requests.create_room_request import CreateRoomRequest
from api.models.responses.room_response import RoomResponse


class CreateRoomClient(BaseClient):
    """
    Create a room as an admin
    """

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
