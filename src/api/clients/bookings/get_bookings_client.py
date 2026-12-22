"""Client for GET /api/bookings."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.responses.booking_response import BookingResponse


class GetBookingsClient(BaseClient):
    """
    List the bookings of one room as staff
    """

    def get_bookings(self, room_id: int, token: str) -> list[BookingResponse]:
        """
        Call GET /api/bookings?room_id= and return the validated bookings
        """

        response: APIResponse = self._check(
            self._request.get(
                Endpoints.BOOKINGS,
                params={"room_id": room_id},
                headers={"Authorization": f"Bearer {token}"},
            )
        )
        return [BookingResponse.model_validate(booking) for booking in response.json()]
