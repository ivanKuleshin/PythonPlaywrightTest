"""Bookings: /api/bookings. Creating is open; listing and deleting need auth."""

from fastapi import APIRouter, Depends, HTTPException, Response, status

from hotel_app.models import Booking, BookingIn
from hotel_app.security import require_role
from hotel_app.store import store

router: APIRouter = APIRouter(prefix="/api/bookings")


@router.get("", dependencies=[Depends(require_role("admin", "receptionist"))])
def list_bookings(room_id: int | None = None) -> list[Booking]:
    bookings: list[Booking] = sorted(store.bookings.values(), key=lambda booking: booking.id)
    return [booking for booking in bookings if room_id is None or booking.room_id == room_id]


@router.post("", status_code=201)
def create_booking(data: BookingIn) -> Booking:
    with store.lock:
        store.get_room_or_404(data.room_id)
        store.ensure_dates_free(data)
        booking: Booking = Booking(id=store.next_booking_id(), **data.model_dump())
        store.bookings[booking.id] = booking
    return booking


@router.delete(
    "/{booking_id}", status_code=204, dependencies=[Depends(require_role("admin", "receptionist"))]
)
def delete_booking(booking_id: int) -> Response:
    with store.lock:
        if store.bookings.pop(booking_id, None) is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "booking not found")
    return Response(status_code=204)
