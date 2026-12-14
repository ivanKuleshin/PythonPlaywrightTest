"""Client for POST /api/bookings."""

from playwright.sync_api import APIResponse

from api.base_api import BaseApi
from api.constants.endpoints import Endpoints
from api.models.models import Booking, BookingRequest


class CreateBookingApi(BaseApi):
    """
    Create a booking (open to guests, so no token)
    """

    def create_booking(self, booking: BookingRequest) -> Booking:
        """
        Call POST /api/bookings and return the validated booking

        Raises Conflict when the dates overlap another booking of the room.
        """

        response: APIResponse = self._check(
            self._request.post(Endpoints.BOOKINGS, data=booking.model_dump())
        )
        return Booking.model_validate(response.json())
