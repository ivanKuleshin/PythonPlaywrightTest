"""Room limits and invalid values for negative tests, copied from hotel_app/README.md."""

MIN_PRICE: int = 1
MAX_PRICE: int = 10_000
MAX_NUMBER_LENGTH: int = 10
MAX_DESCRIPTION_LENGTH: int = 500
MAX_GUESTS_RANGE: tuple[int, int] = (1, 6)
PRICE_TOO_LOW: str = "Price: Input should be greater than 0"

# invalid room numbers
TOO_LONG_ROOM_NUMBER: str = "1" * (MAX_NUMBER_LENGTH + 1)
ROOM_NUMBER_WITH_SPACE: str = "R 201"
