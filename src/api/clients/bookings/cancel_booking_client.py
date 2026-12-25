"""Client for POST /api/public/bookings/{reference}/cancel."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.responses.public_booking_response import PublicBookingResponse


class CancelBookingClient(BaseClient):
    """
    Cancel a booking as its guest (no token)
    """

    def cancel_booking(self, reference: str) -> PublicBookingResponse:
        """
        Call POST /api/public/bookings/{reference}/cancel and return the cancelled booking

        Raises Conflict when it is already cancelled or too close to check-in.
        """

        response: APIResponse = self._check(
            self._request.post(Endpoints.PUBLIC_BOOKING_CANCEL.format(reference=reference))
        )
        return PublicBookingResponse.model_validate(response.json())
