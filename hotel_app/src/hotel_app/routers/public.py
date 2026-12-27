"""Public guest endpoints: availability search and booking lookup by reference."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from hotel_app.config import ROOM_TYPES
from hotel_app.models import Booking, PublicBooking, Room
from hotel_app.store import store

router: APIRouter = APIRouter()


@router.get("/api/availability")
def availability(
    checkin: date,
    checkout: date,
    type: str | None = None,
    guests: Annotated[int | None, Query(ge=1, le=6)] = None,
) -> list[Room]:
    if checkout <= checkin:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "checkout must be after checkin")
    if type is not None and type not in ROOM_TYPES:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, f"type must be one of {', '.join(ROOM_TYPES)}"
        )
    store.ensure_checkin_not_past(checkin)
    with store.lock:
        busy: set[int] = {
            booking.room_id
            for booking in store.bookings.values()
            if booking.status == "booked"
            and checkin < booking.checkout
            and booking.checkin < checkout
        }
        rooms: list[Room] = [
            room
            for room in store.rooms.values()
            if room.id not in busy
            and store.is_within_window(room, checkin, checkout)
            and (type is None or room.type == type)
            and (guests is None or room.max_guests >= guests)
        ]
    return sorted(rooms, key=lambda room: (room.price, room.number))


@router.get("/api/public/bookings/{reference}")
def public_booking(reference: str) -> PublicBooking:
    with store.lock:
        return _public_view(_find_booking_or_404(reference))


# No sign-in: guests have no accounts, so knowing the reference is enough.
@router.post("/api/public/bookings/{reference}/cancel")
def cancel_public_booking(reference: str) -> PublicBooking:
    with store.lock:
        booking: Booking = _find_booking_or_404(reference)
        if booking.status == "cancelled":
            raise HTTPException(status.HTTP_409_CONFLICT, "booking is already cancelled")
        if not store.can_cancel(booking):
            raise HTTPException(
                status.HTTP_409_CONFLICT, "free cancellation ended 2 days before check-in"
            )
        booking.status = "cancelled"
        return _public_view(booking)


def _find_booking_or_404(reference: str) -> Booking:
    booking: Booking | None = next(
        (b for b in store.bookings.values() if b.reference == reference), None
    )
    if booking is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "booking not found")
    return booking


def _public_view(booking: Booking) -> PublicBooking:
    room: Room = store.get_room_or_404(booking.room_id)
    nights: int = (booking.checkout - booking.checkin).days
    return PublicBooking(
        reference=booking.reference,
        guest_name=booking.guest_name,
        room_number=room.number,
        room_type=room.type,
        checkin=booking.checkin,
        checkout=booking.checkout,
        nights=nights,
        total_price=nights * room.price,
        status=booking.status,
        cancellable=store.can_cancel(booking),
    )
