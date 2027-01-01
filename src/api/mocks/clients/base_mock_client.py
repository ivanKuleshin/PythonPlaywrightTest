"""Base class shared by all mock clients."""

import re
from collections.abc import Callable
from http import HTTPMethod
from urllib.parse import urljoin

from playwright.sync_api import Page, Route

from api.mocks.held_route_mock import HeldRouteMock
from api.mocks.route_mock import RouteMock
from config import settings

_SERVER_ERROR_BODY: str = "Internal Server Error"


class BaseMockClient:
    """
    Mocks the requests of one page. It sees only the page's requests, not the API clients'.

    `remove_all()` must be called after the test; the mock fixtures do it.
    """

    def __init__(self, page: Page) -> None:
        self._page: Page = page
        self._mocks: list[RouteMock] = []

    def remove_all(self) -> None:
        """
        Remove this client's mocks and drop the requests they still hold
        """

        # not page.unroute_all: it also removes other clients' mocks
        # and waits for their held requests
        for mock in self._mocks:
            mock.remove()

    def _block(self, method: HTTPMethod, path: str) -> RouteMock:
        return self._answer_with(method, path, lambda route: route.abort())

    def _fail(self, method: HTTPMethod, path: str) -> RouteMock:
        return self._answer_with(
            method,
            path,
            lambda route: route.fulfill(
                status=500, content_type="text/plain", body=_SERVER_ERROR_BODY
            ),
        )

    def _answer_with(
        self, method: HTTPMethod, path: str, answer: Callable[[Route], None]
    ) -> RouteMock:
        mock: RouteMock = RouteMock(self._page, method, self._url_pattern(path), answer)
        self._mocks.append(mock)
        return mock

    def _hold(self, method: HTTPMethod, path: str, *, first_only: bool = False) -> HeldRouteMock:
        mock: HeldRouteMock = HeldRouteMock(
            self._page, method, self._url_pattern(path), first_only=first_only
        )
        self._mocks.append(mock)
        return mock

    @staticmethod
    def _url_pattern(path: str) -> re.Pattern[str]:
        # the exact path with any query; a regex, unlike a function, is filtered in the browser
        return re.compile(re.escape(urljoin(settings.base_url, path)) + r"(\?.*)?$")
