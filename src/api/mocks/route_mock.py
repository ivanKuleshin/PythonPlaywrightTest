"""Handle of one mocked endpoint."""

from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager

from playwright.sync_api import Page, Request, Route

# enough round trips to the browser for a sent request to reach the handler
_HANDLER_ROUND_TRIPS: int = 100


class RouteMock:
    """
    Answers one HTTP method of one path in the page; other methods pass through
    """

    def __init__(
        self,
        page: Page,
        method: str,
        matches_url: Callable[[str], bool],
        answer: Callable[[Route], None],
    ) -> None:
        self._page: Page = page
        self._method: str = method
        self._matches_url: Callable[[str], bool] = matches_url
        self._answer: Callable[[Route], None] = answer
        self._count: int = 0

        # mock registration for the page
        page.route(matches_url, self._handle)

    @property
    def count(self) -> int:
        """
        How many requests the mock has caught
        """

        return self._count

    @contextmanager
    def expect_request(self) -> Iterator[None]:
        """
        Wait until the mock has caught a request the page sends during the `with` block
        """

        count: int = self._count
        with self._page.expect_request(self._is_mocked):
            yield
        # the request event comes before the handler, which runs only during a Playwright call
        for _ in range(_HANDLER_ROUND_TRIPS):
            if self._count > count:
                return
            self._page.evaluate("0")
        raise AssertionError("the page sent the request, but the mock did not catch it")

    def expect_failure(self) -> AbstractContextManager:
        """
        Wait for a blocked request to fail, during the `with` block
        """

        return self._page.expect_event("requestfailed", self._is_mocked)

    def remove(self) -> None:
        """
        Stop mocking, so the next request reaches the app
        """

        self._page.unroute(self._matches_url, self._handle)

    def _is_mocked(self, request: Request) -> bool:
        return request.method == self._method and self._matches_url(request.url)

    def _handle(self, route: Route) -> None:
        # fallback, not continue_: another mock of the same path may want this method
        if route.request.method != self._method:
            route.fallback()
            return
        self._count += 1
        self._answer(route)
