"""Client for GET /api/rooms/by-number/{number}."""

from playwright.sync_api import APIResponse

from api.base_api import BaseApi
from api.constants.endpoints import Endpoints
from api.models.models import Room


class GetRoomByNumberApi(BaseApi):
    """
    Look a room up by its number (public endpoint, letter case ignored)
    """

    def get_room(self, number: str) -> Room:
        """
        Call GET /api/rooms/by-number/{number} and return the validated room

        Raises NotFound when there is no such room.
        """

        response: APIResponse = self._check(
            self._request.get(Endpoints.ROOM_BY_NUMBER.format(number=number))
        )
        return Room.model_validate(response.json())
