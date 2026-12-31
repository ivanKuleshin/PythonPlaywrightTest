"""Base class of the UI builders."""

from abc import ABC

from data_builders.base.base_builder import BaseBuilder
from pages.models.base_model import BaseUiModel


class BaseUiBuilder[T: BaseUiModel](BaseBuilder[T], ABC):
    """
    A builder whose build() returns a child of BaseUiModel
    """
