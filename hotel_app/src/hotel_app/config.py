"""Settings and spec constants of the Hotel app."""

import os
from pathlib import Path

STATIC_DIR: Path = Path(__file__).parent / "static"

# Demo-only credentials; override them with environment variables.
ADMIN_USER: str = os.environ.get("HOTEL_ADMIN_USER", "admin")
ADMIN_PASSWORD: str = os.environ.get("HOTEL_ADMIN_PASSWORD", "hotel-demo")

ROOM_TYPES: tuple[str, ...] = ("Single", "Double", "Twin", "Family", "Suite")
AMENITIES: tuple[str, ...] = ("Wi-Fi", "TV", "Balcony", "Minibar", "Sea view")


def latency_ms() -> int:
    """Extra delay for /api calls (HOTEL_LATENCY_MS), read on every request."""

    return int(os.environ.get("HOTEL_LATENCY_MS", "0") or 0)
