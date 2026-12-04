import json
from typing import Any

import pytest
import requests
from playwright.sync_api import APIRequestContext, Playwright


@pytest.mark.smoke
def test_get_users(playwright: Playwright, api_token: str) -> None:
    """
    Test the GET /users endpoint of the GoRest API using Playwright
    """

    request: APIRequestContext = playwright.request.new_context()
    url: str = "https://gorest.co.in/public/v3/users"
    params: dict[str, bool | float | str] = {"page[size]": 10}

    try:
        response = request.get(
            url,
            params=params,
            headers={
                "Authorization": f"Bearer {api_token}",
                "Accept": "application/json",
            },
        )
        # json() turns the response body into Python objects (dict, list, str, ...)
        body: dict[str, Any] = response.json()
    finally:
        request.dispose()

    assert response.status == 200

    # Header names are lowercase in Playwright; the value may add "; charset=..."
    content_type: str = response.headers["content-type"]
    assert content_type.startswith("application/json")

    # "data" holds the list of users; [0] is the first one
    first_user: dict[str, Any] = body["data"][0]
    # indent=2 pretty prints the JSON with each field on its own line
    print(json.dumps(first_user, indent=2))


def test_get_users_with_requests(api_token: str) -> None:
    """
    Test the GET /users endpoint of the GoRest API using the requests library
    """

    url: str = "https://gorest.co.in/public/v3/users"
    params: dict[str, bool | float | str] = {"page[size]": 10}

    response: requests.Response = requests.get(
        url,
        params=params,
        headers={
            "Authorization": f"Bearer {api_token}",
            "Accept": "application/json",
        },
        timeout=10,
    )
    # json() turns the response body into Python objects (dict, list, str, ...)
    body: dict[str, Any] = response.json()

    assert response.status_code == 200

    # requests matches header names case-insensitively; the value may add charset
    # like "; charset=..."
    content_type: str = response.headers["content-type"]
    assert content_type.startswith("application/json")

    # "data" holds the list of users; [0] is the first one
    first_user: dict[str, Any] = body["data"][0]
    # indent=2 pretty prints the JSON with each field on its own line
    print(json.dumps(first_user, indent=2))
