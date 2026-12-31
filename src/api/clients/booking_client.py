"""Client for /api/bookings and /api/public/bookings."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.requests.create_booking_request import CreateBookingRequest
from api.models.responses.booking_response import BookingResponse
from api.models.responses.public_booking_response import PublicBookingResponse


class BookingClient(BaseClient):
    """
    Bookings
    """

    def get_bookings(self, room_id: int, token: str) -> list[BookingResponse]:
        """
        Call GET /api/bookings?room_id= and return the validated bookings
        """

        response: APIResponse = self._check(
            self._request.get(
                Endpoints.BOOKINGS,
                params={"room_id": room_id},  # type: ignore[arg-type]
                headers={"Authorization": f"Bearer {token}"},
            )
        )
        return [BookingResponse.model_validate(booking) for booking in response.json()]

    def create_booking(self, booking: CreateBookingRequest) -> BookingResponse:
        """
        Call POST /api/bookings and return the validated booking

        Raises Conflict when the dates overlap another booking of the room.
        """

        response: APIResponse = self._check(
            self._request.post(Endpoints.BOOKINGS, data=booking.model_dump())
        )
        return BookingResponse.model_validate(response.json())

    def cancel_booking(self, reference: str) -> PublicBookingResponse:
        """
        Call POST /api/public/bookings/{reference}/cancel and return the canceled booking

        Raises Conflict when it is already canceled or too close to check in.
        """

        response: APIResponse = self._check(
            self._request.post(Endpoints.PUBLIC_BOOKING_CANCEL.format(reference=reference))
        )
        return PublicBookingResponse.model_validate(response.json())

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
