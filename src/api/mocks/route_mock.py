"""Handle of one mocked endpoint."""

import re
import time
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager
from http import HTTPMethod

from playwright.sync_api import Page, Request, Route

from config import settings


class RouteMock:
    """
    Answers one HTTP method of one path in the page; other methods pass through
    """

    def __init__(
        self,
        page: Page,
        method: HTTPMethod,
        url_pattern: re.Pattern[str],
        answer: Callable[[Route], None],
    ) -> None:
        self._page: Page = page
        self._method: HTTPMethod = method
        self._url_pattern: re.Pattern[str] = url_pattern
        self._answer: Callable[[Route], None] = answer
        self._count: int = 0

        # mock registration for the page
        page.route(url_pattern, self._handle)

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
        deadline: float = time.monotonic() + settings.expect_timeout_ms / 1000
        while self._count == count:
            if time.monotonic() > deadline:
                raise AssertionError("the page sent the request, but the mock did not catch it")
            self._page.evaluate("0")

    def expect_failure(self) -> AbstractContextManager:
        """
        Wait for a blocked request to fail, during the `with` block
        """

        return self._page.expect_event("requestfailed", self._is_mocked)

    def remove(self) -> None:
        """
        Stop mocking, so the next request reaches the app
        """

        self._page.unroute(self._url_pattern, self._handle)

    def _is_mocked(self, request: Request) -> bool:
        return request.method == self._method and bool(self._url_pattern.match(request.url))

    def _handle(self, route: Route) -> None:
        # fallback, not continue_: another mock of the same path may want this method
        if route.request.method != self._method:
            route.fallback()
            return
        self._count += 1
        self._answer(route)
