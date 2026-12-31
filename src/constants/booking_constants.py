"""Booking rules, copied from hotel_app/README.md."""

# a guest can cancel when check-in is at least this many days after today
FREE_CANCELLATION_DAYS: int = 2

# values of a booking built by default; far in the future, so it cannot clash with other tests
GUEST_NAME_PREFIX: str = "Guest-"
DEFAULT_CHECKIN: str = "2030-01-10"
DEFAULT_CHECKOUT: str = "2030-01-12"
