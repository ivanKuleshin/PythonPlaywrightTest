---
paths:
  - "src/api/mocks/**/*.py"
  - "tests/**/*.py"
---

# API mocks

A mock answers a request of the browser page instead of the app, for states that are hard to
create in the real app: network failures, server errors and slow answers.

- **Tests never call `page.route`.** They use a mock client from a fixture (`room_mock`,
  `booking_mock`, `user_mock`, `contact_mock`, `auth_mock`; `tests/fixtures/mock_fixtures.py`).
  `scripts/check_test_layers.py` fails on `route`, `unroute`, `unroute_all` and `route_from_har`
  in `tests/`.
- **Mock clients are a facade**, like the API clients: one class per business area in
  `src/api/mocks/clients/`, all inheriting `BaseMockClient`. The handles they return (`RouteMock`,
  `HeldRouteMock`) are in `src/api/mocks/`. Methods name the intent (`block_create()`,
  `hold_cancel(reference)`), never an HTTP method, path or route. Add one only when a test needs it.
- A mock matches one HTTP method and one exact path from `Endpoints` (the query is ignored). Other
  methods are passed on with `route.fallback()`, so mocks can be combined. Use the base class
  primitives (`_block`, `_fail`, `_hold`, `_answer_with`).
- Every method returns a handle: `count`, `expect_request()`, `expect_failure()` (blocked
  requests) and `remove()`. A held request also has `release()`. The fixtures remove each
  client's own mocks after the test; never use `unroute_all`, which waits for other mocks' held requests.
- Mocks see only the page's requests. The API clients and steps still reach the real app.
- **Prove the mock was hit.** Wrap the action in `expect_request()` or `expect_failure()`, or
  assert `count` after the page shows the result. `expect_request()` returns once the mock has
  caught the request. Otherwise a test can pass without the mock.
- **Do not mock what the test checks.** A mocked list makes "the item is not in the list" pass
  whatever the app did. Mock only the request whose failure or delay is under test.
- Keep at least one unmocked test per flow, so a mock cannot hide a real break.
- Set the mock before the request starts. For a request sent on page load, mock before the page
  opens; for a later one, open the page first.
