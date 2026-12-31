"""Base class of the API builders."""

from abc import ABC

from pydantic import BaseModel

from data_builders.base.base_builder import BaseBuilder


class BaseApiBuilder[T: BaseModel](BaseBuilder[T], ABC):
    """
    A builder whose build() returns a Pydantic model
    """
