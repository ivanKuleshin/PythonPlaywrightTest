"""Framework settings, read once from environment variables."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# override=True: a value in tests/.env wins over a real environment variable.
# On a Path, "/" joins parts (repo root / tests / .env); it is not division.
load_dotenv(Path(__file__).parent.parent / "tests" / ".env", override=True)


# @dataclass generates __init__ from the fields below; frozen=True makes the values read-only.
@dataclass(frozen=True)
class Settings:
    """
    Values the tests need to reach and sign in to the Hotel app
    """

    base_url: str
    admin_username: str
    admin_password: str


settings: Settings = Settings(
    base_url=os.environ.get("HOTEL_BASE_URL", "http://127.0.0.1:8765"),
    admin_username=os.environ.get("HOTEL_ADMIN_USER", "admin"),
    admin_password=os.environ.get("HOTEL_ADMIN_PASSWORD", "hotel-demo"),
)
