"""Base class of every test data builder, and the unique values that builders share."""

from abc import ABC, abstractmethod
from uuid import uuid4

from constants.booking_constants import GUEST_NAME_PREFIX
from constants.room_constants import ROOM_NUMBER_PREFIX


def unique_room_number(length: int = 8) -> str:
    """
    Return a room number that no other test uses (10 characters by default, the maximum)
    """

    return ROOM_NUMBER_PREFIX + uuid4().hex[:length]


def unique_guest_name() -> str:
    """
    Return a guest name that no other test uses
    """

    return GUEST_NAME_PREFIX + uuid4().hex[:8]


class BaseBuilder[T](ABC):
    """
    Interface of a builder: T is the model that build() returns

    A child class without build() cannot be instantiated.
    """

    @abstractmethod
    def build(self) -> T:
        """
        Return the model that holds the builder's values
        """
