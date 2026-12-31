"""Room limits and invalid values for negative tests, copied from hotel_app/README.md."""

MIN_PRICE: int = 1
MAX_PRICE: int = 10_000
MAX_NUMBER_LENGTH: int = 10
MAX_DESCRIPTION_LENGTH: int = 500
MAX_GUESTS_RANGE: tuple[int, int] = (1, 6)
PRICE_TOO_LOW: str = "Price: Input should be greater than 0"

# messages shown by the rooms page, with the room number as {number}
MESSAGE_ROOM_ADDED: str = "Room {number} added"
MESSAGE_ROOM_UPDATED: str = "Room {number} updated"
MESSAGE_ROOM_DELETED: str = "Room {number} deleted"
MESSAGE_ROOM_EXISTS: str = "room {number} already exists"
CONFIRM_DELETE_ROOM: str = "Delete room {number}?"

# the stay is outside the room's Available from / Available to dates
MESSAGE_ROOM_NOT_AVAILABLE: str = "room is not available for these dates"
WINDOW_OUT_OF_ORDER: str = "Available to: Value error, must be after Available from"

# invalid room numbers
TOO_LONG_ROOM_NUMBER: str = "1" * (MAX_NUMBER_LENGTH + 1)
ROOM_NUMBER_WITH_SPACE: str = "R 201"

# values of a room built by default
ROOM_NUMBER_PREFIX: str = "R-"
DEFAULT_ROOM_PRICE: int = 100
DEFAULT_MAX_GUESTS: int = 2
