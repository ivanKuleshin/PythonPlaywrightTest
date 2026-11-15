import json

from playwright.sync_api import Page


def test_mock_user(page: Page) -> None:
    """
    Mock every request from this page to /public/v3/users, whatever the HTTP method.
    Any browser call to that URL (fetch, XHR, navigation) gets the mock body and 201.
    Check that the page's fetch receives 201 and the body matches the mock.

    The mock is created by page.route(url_pattern, handler). It is the line that
    intercepts the matching request before it reaches the server. The handler
    (the lambda) answers it with route.fulfill(...), which sets the status, content type
    and body. The mock applies only to this page.
    """

    # Mocked body shaped like the GoREST list response: "data" list plus "meta"
    mock_data: dict[str, object] = {
        "data": [
            {
                "created_at": "2000-01-01T00:00:00Z",
                "email": "mock.user@example.com",
                "id": 1,
                "name": "Mock User",
                "read_only": True,
                "status": "active",
                "updated_at": "2000-01-01T00:00:00Z",
            },
        ],
        "meta": {"has_more": False, "next_cursor": None, "total": None},
    }

    # Problem: inside the lambda, the IDE does not know that route is a Route,
    # so route.fulfill(...) gets no autocomplete or type hints.
    # Quick resolve: define the handler with def and a Route type hint, then pass its name
    # to page.route instead of the lambda.
    page.route(
        "**/public/v3/users",
        # lambda = small unnamed function, called once per intercepted request
        lambda route: route.fulfill(
            status=201, content_type="application/json", body=json.dumps(mock_data)
        ),
    )

    with page.expect_response("**/public/v3/users") as response_info:
        page.evaluate("""
                      async () => {
                          await fetch('https://gorest.co.in/public/v3/users', {
                              method: 'POST',
                              headers: {
                                  'Content-Type': 'application/json'
                              }
                          });
                      }
                      """)
        body = response_info.value.json()

        assert response_info.value.status == 201
        assert body == mock_data
