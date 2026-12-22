"""Client for DELETE /api/rooms/{id}."""

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints


class DeleteRoomClient(BaseClient):
    """
    Delete a room as an admin
    """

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
