"""Client for POST /api/bookings."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.requests.create_booking_request import CreateBookingRequest
from api.models.responses.booking_response import BookingResponse


class CreateBookingClient(BaseClient):
    """
    Create a booking (open to guests, so no token)
    """

    def create_booking(self, booking: CreateBookingRequest) -> BookingResponse:
        """
        Call POST /api/bookings and return the validated booking

        Raises Conflict when the dates overlap another booking of the room.
        """

        response: APIResponse = self._check(
            self._request.post(Endpoints.BOOKINGS, data=booking.model_dump())
        )
        return BookingResponse.model_validate(response.json())
