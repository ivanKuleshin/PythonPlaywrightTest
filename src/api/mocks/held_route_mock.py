"""Handle of an endpoint whose requests wait until the test answers them."""

from collections.abc import Callable

from playwright.sync_api import Page, Route

from api.mocks.route_mock import RouteMock


class HeldRouteMock(RouteMock):
    """
    Holds the caught requests, so the test can check the page while it waits for the answer
    """

    def __init__(
        self,
        page: Page,
        method: str,
        matches_url: Callable[[str], bool],
        *,
        first_only: bool = False,
    ) -> None:
        self._pending: list[Route] = []
        self._first_only: bool = first_only
        super().__init__(page, method, matches_url, self._hold)

    def release(self) -> None:
        """
        Let the oldest held request reach the app
        """

        self._pending.pop(0).fallback()

    def abort_pending(self) -> None:
        """
        Drop every request that is still held
        """

        while self._pending:
            self._pending.pop(0).abort()

    def remove(self) -> None:
        self.abort_pending()
        super().remove()

    def _hold(self, route: Route) -> None:
        if self._first_only and self.count > 1:
            route.fallback()
            return
        self._pending.append(route)
