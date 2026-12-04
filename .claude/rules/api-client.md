---
paths:
  - "src/api/**/*.py"
---

# API client

- One typed client per resource group (auth, rooms, bookings), with the base URL from `src/config.py`. Tests call methods such as `create_room(room) -> Room`, never `requests`/`APIRequestContext` directly.
- Describe requests and responses with Pydantic models in `src/api/models.py`. Write them yourself from `hotel_app/README.md`; never import `hotel_app.models` (the tests are an independent oracle).
- Validate every successful response against its model (`Room.model_validate(response.json())`). A schema change then fails loudly in the client.
- Map error statuses to exceptions (`Unauthorized` for 401, `NotFound` for 404, `Conflict` for 409, `ValidationFailed` for 422). Negative tests check with `pytest.raises(Conflict)`.
- Clients hold no assertions beyond schema validation and status mapping; test outcomes are checked in tests.
- Pass the auth token in explicitly (constructor or method argument) and send it only as an `Authorization: Bearer` header. Never keep a module-level token: each worker and each logout test needs its own.
- **The client must not keep cookies.** `POST /api/auth/login` also sets a `token` cookie, and both `requests.Session` and Playwright's `APIRequestContext` store it. A stored cookie authenticates later calls without the header, so a "no token → 401" test would pass by accident. Use a cookie-less session (or clear the cookie jar right after login), and give unauthenticated tests their own client with no token.
- The only exception is a logout call that is meant to invalidate the token: the app reads the token for logout from the `token` cookie only (see `tests.md`). Send that cookie explicitly for that one request.
