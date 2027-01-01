---
paths:
  - "src/api/**/*.py"
---

# API client

- **Clients are a facade over HTTP.** A test calls an intent-level method (`create_room(room)`) and never deals with paths, headers, status codes or JSON. All clients live directly in `src/api/clients/`.
- **One client class per business area**, not per endpoint: `AuthClient`, `RoomClient`, `BookingClient`, `UserClient` and `ContactClient`, each in its own file (`room_client.py`). It has one public method for each endpoint of that area that a test uses (`create_room`, `get_rooms`, `delete_room`). All inherit `BaseClient` (`src/api/clients/base_client.py`). Tests call methods such as `RoomClient(request).create_room(room, token) -> RoomResponse`, never `APIRequestContext` directly.
- **Layers:** test → client (`RoomClient`) → `BaseClient._check` → Playwright `APIRequestContext`.
- **Adding an endpoint:** (1) add the path to `Endpoints`, (2) add any needed request and response models, one class per file, to `src/api/models/requests/` and `src/api/models/responses/`, (3) add a method to the client of that area. Create a new client only for a new business area; it inherits `BaseClient`. Add a method only when a test needs the endpoint.
- **Paths live only in `src/api/constants/endpoints.py`** (`Endpoints.LOGIN`, `Endpoints.ROOM.format(id=room_id)`). Never write a path string in a client or a test; add a new path there first.
- **Playwright only**: requests go through `APIRequestContext` (`playwright.request.new_context(base_url=settings.base_url)`). Do not add `requests` or `httpx`.
- The caller creates the context and disposes it (`request.dispose()`, in a `finally` or fixture finalizer). Clients never create or dispose it.
- **Request model names follow the client action.** Use the method name in PascalCase followed by `Request`, and use the same name in snake_case for the module. For example, `create_user()` uses `CreateUserRequest` in `create_user_request.py`, `update_user()` uses `UpdateUserRequest` in `update_user_request.py`, and `login()` uses `LoginRequest` in `login_request.py`. Do not create an empty request model for a call that needs only a simple argument, such as a user ID.
- Describe requests and responses with Pydantic models: one class per file in `src/api/models/requests/` and `src/api/models/responses/`. Response model names describe the data returned, such as `RoomResponse`. A response model does not inherit from a request model. They are plain models: valid test instances come from the builders in `src/data_builders/` (see `test-data.md`), not from the models themselves. Write them yourself from `hotel_app/README.md`; never import `hotel_app.models` (the tests are an independent oracle).
- Validate every successful response against its model (`RoomResponse.model_validate(response.json())`). A schema change then fails loudly in the client.
- Map error statuses to exceptions in `BaseClient._check` (`Unauthorized` 401, `Forbidden` 403, `NotFound` 404, `Conflict` 409, `ValidationFailed` 422; all subclass `ApiError`, `src/api/constants/exceptions.py`). Negative tests check with `pytest.raises(Conflict)`.
- Faking the page's requests is the job of the mock clients in `src/api/mocks/` (see `mocks.md`), not of these clients.
- Clients hold no assertions beyond schema validation and status mapping; test outcomes are checked in tests.
- Pass the auth token in explicitly (constructor or method argument) and send it only as an `Authorization: Bearer` header. Never keep a module-level token: each worker and each logout test needs its own.
- **The client must not keep cookies.** `POST /api/auth/login` also sets a `token` cookie, and a Playwright `APIRequestContext` stores it. A stored cookie authenticates later calls without the header, so a "no token → 401" test would pass by accident. Dispose the context right after login, and give unauthenticated tests their own fresh context with no token. Exception: signing the browser in for a UI test calls `AuthClient(page.context.request).login(...)`, so that the cookie does land in the browser (see `tests.md`, Auth in UI tests).
- The only exception is a logout call that is meant to invalidate the token: the app reads the token for logout from the `token` cookie only (see `tests.md`). Send that cookie explicitly for that one request.
