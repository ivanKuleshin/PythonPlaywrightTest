"""Room catalogue: /api/rooms. Reads are open; changes need the admin role."""

from fastapi import APIRouter, Depends, HTTPException, Response, status

from hotel_app.models import Room, RoomIn
from hotel_app.security import require_role
from hotel_app.store import store

router: APIRouter = APIRouter(prefix="/api/rooms")


# "" (not "/") keeps the path /api/rooms without a trailing slash.
@router.get("")
def list_rooms() -> list[Room]:
    return sorted(store.rooms.values(), key=lambda room: room.id)


# Declared before "/{room_id}" so "by-number" is never parsed as a room id.
@router.get("/by-number/{number}")
def get_room_by_number(number: str) -> Room:
    room: Room | None = store.find_room_by_number(number)
    if room is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "room not found")
    return room


@router.get("/{room_id}")
def get_room(room_id: int) -> Room:
    return store.get_room_or_404(room_id)


@router.post("", status_code=201, dependencies=[Depends(require_role("admin"))])
def create_room(data: RoomIn) -> Room:
    with store.lock:
        store.ensure_unique_number(data.number)
        room: Room = Room(id=store.next_room_id(), **data.model_dump())
        store.rooms[room.id] = room
    return room


@router.put("/{room_id}", dependencies=[Depends(require_role("admin"))])
def update_room(room_id: int, data: RoomIn) -> Room:
    with store.lock:
        store.get_room_or_404(room_id)
        store.ensure_unique_number(data.number, exclude_id=room_id)
        room: Room = Room(id=room_id, **data.model_dump())
        store.rooms[room_id] = room
    return room


@router.delete("/{room_id}", status_code=204, dependencies=[Depends(require_role("admin"))])
def delete_room(room_id: int) -> Response:
    with store.lock:
        store.get_room_or_404(room_id)
        store.ensure_room_has_no_bookings(room_id)
        # Only cancelled ones are left; without the room their confirmation pages would break.
        store.delete_room_bookings(room_id)
        del store.rooms[room_id]
    return Response(status_code=204)
