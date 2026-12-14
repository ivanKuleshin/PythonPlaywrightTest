"""Client for DELETE /api/bookings/{id}."""

from api.base_api import BaseApi
from api.constants.endpoints import Endpoints


class DeleteBookingApi(BaseApi):
    """
    Delete a booking as staff
    """

    def delete_booking(self, booking_id: int, token: str) -> None:
        """
        Call DELETE /api/bookings/{id}
        """

        self._check(
            self._request.delete(
                Endpoints.BOOKING.format(id=booking_id),
                headers={"Authorization": f"Bearer {token}"},
            )
        )
