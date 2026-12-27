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


@router.get("/{booking_id}", dependencies=[Depends(require_role("admin", "receptionist"))])
def get_booking(booking_id: int) -> Booking:
    booking: Booking | None = store.bookings.get(booking_id)
    if booking is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "booking not found")
    return booking


@router.post("", status_code=201)
def create_booking(data: BookingIn) -> Booking:
    with store.lock:
        store.get_room_or_404(data.room_id)
        store.ensure_checkin_not_past(data.checkin)
        store.ensure_within_window(data)
        store.ensure_dates_free(data)
        booking: Booking = Booking(
            id=store.next_booking_id(),
            reference=store.new_reference(),
            **data.model_dump(),
        )
        store.bookings[booking.id] = booking
    return booking


@router.put("/{booking_id}", dependencies=[Depends(require_role("admin", "receptionist"))])
def update_booking(booking_id: int, data: BookingIn) -> Booking:
    with store.lock:
        if booking_id not in store.bookings:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "booking not found")
        if store.bookings[booking_id].status == "cancelled":
            raise HTTPException(status.HTTP_409_CONFLICT, "booking is cancelled")
        store.get_room_or_404(data.room_id)
        # A stay that has already started stays editable while its check-in is unchanged.
        old: Booking = store.bookings[booking_id]
        if data.checkin != old.checkin:
            store.ensure_checkin_not_past(data.checkin)
        # A window narrowed later does not block edits that keep the room and dates.
        if (data.room_id, data.checkin, data.checkout) != (old.room_id, old.checkin, old.checkout):
            store.ensure_within_window(data)
        store.ensure_dates_free(data, exclude_id=booking_id)
        booking: Booking = Booking(
            id=booking_id,
            reference=store.bookings[booking_id].reference,
            **data.model_dump(),
        )
        store.bookings[booking_id] = booking
    return booking


@router.delete(
    "/{booking_id}", status_code=204, dependencies=[Depends(require_role("admin", "receptionist"))]
)
def delete_booking(booking_id: int) -> Response:
    with store.lock:
        if store.bookings.pop(booking_id, None) is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "booking not found")
    return Response(status_code=204)
