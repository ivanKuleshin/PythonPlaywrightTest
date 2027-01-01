"""Handle of an endpoint whose requests wait until the test answers them."""

import re
from http import HTTPMethod

from playwright.sync_api import Page, Route

from api.mocks.route_mock import RouteMock


class HeldRouteMock(RouteMock):
    """
    Holds the caught requests, so the test can check the page while it waits for the answer
    """

    def __init__(
        self,
        page: Page,
        method: HTTPMethod,
        url_pattern: re.Pattern[str],
        *,
        first_only: bool = False,
    ) -> None:
        self._pending: list[Route] = []
        self._first_only: bool = first_only
        super().__init__(page, method, url_pattern, self._hold)

    def release(self) -> None:
        """
        Let the oldest held request reach the app
        """

        self._pending.pop(0).fallback()

    def remove(self) -> None:
        """
        Drop the requests still held and stop mocking
        """

        while self._pending:
            self._pending.pop(0).abort()
        super().remove()

    def _hold(self, route: Route) -> None:
        if self._first_only and self.count > 1:
            route.fallback()
            return
        self._pending.append(route)
