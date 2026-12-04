---
paths:
  - "src/api/**/*.py"
---

# API client

- One typed client per resource group (auth, rooms, bookings), all built on one HTTP session with the base URL from `src/config.py`. Tests call methods such as `create_room(room) -> Room`, never `requests`/`APIRequestContext` directly.
- Describe requests and responses with Pydantic models in `src/api/models.py`. Write them yourself from `hotel_app/README.md`; never import `hotel_app.models` (the tests are an independent oracle).
- Validate every successful response against its model (`Room.model_validate(response.json())`). A schema change then fails loudly in the client.
- Map error statuses to exceptions (`Unauthorized` for 401, `NotFound` for 404, `Conflict` for 409, `ValidationFailed` for 422). Negative tests check with `pytest.raises(Conflict)`.
- Clients hold no assertions beyond schema validation and status mapping; test outcomes are checked in tests.
- Pass the auth token in explicitly (constructor or method argument). Never keep a module-level token: each worker and each logout test needs its own.
