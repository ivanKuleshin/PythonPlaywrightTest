---
paths:
  - "tests/**/*.py"
---

# Test conventions

## Format

- Every test function has a docstring. Put the opening and closing `"""` on their own lines, with a short description of what the test checks between them, like this:

  ```python
  def test_create_room(create_room_api: CreateRoomApi) -> None:
      """
      Test that POST /api/rooms creates a room
      """

      room: Room = create_room_api.create_room(a_room())
  ```

- Insert a blank line between the docstring and the first line of test code.
- Mark the parts of every test body with the bare comments `# Given`, `# When` and `# Then`, with no description. Leave out `# Given` when there is no setup in the test body (a fixture did it). `# Then` holds only assertions. Separate the blocks with a blank line.
- Put tests in the folder for their layer: `tests/api/`, `tests/ui/` or `tests/e2e/`. The folder sets the `api`, `ui` or `e2e` marker automatically (`tests/conftest.py`); add `smoke` or `regression` by hand. Markers are strict: an unregistered marker fails the run.

## Parametrized tests

- Give every case a readable `id` with `pytest.param(..., id="wrong-password")`, so a failure names the case instead of showing `username0-password0`.
- Put an expected value (such as an error message) in a named constant. Where it lives depends on how many places use it:
  - Used by one test only: a local constant inside that test, in the `# Given` block. Do not move it to the top of the file.
  - Used by several tests in one file: a constant at the top of the file, with the `_` prefix.
  - Used by several files: a constant in `src/data/`.

  ```python
  # one test uses the message: keep it local
  def test_login_with_invalid_credentials(login_page: LoginPage, ...) -> None:
      """
      Test that invalid credentials show an error and keep the user on the login page
      """

      # Given
      _INVALID_CREDENTIALS_MESSAGE: str = "invalid username or password"

      # When
      login_page.login(username, password)

      # Then
      expect(login_page.error).to_have_text(_INVALID_CREDENTIALS_MESSAGE)


  # two tests in this file use it: move it to the top of the file
  _INVALID_CREDENTIALS_MESSAGE: str = "invalid username or password"
  ```

## Layering

- Tests contain no raw selectors and no raw HTTP calls. UI goes through page objects (`src/pages/`), API through the typed client (`src/api/`), data through factories (`src/data/`).
- Tests are an independent oracle: never import from `hotel_app`. Copy spec values (room types, limits) from `hotel_app/README.md` into `src/data/`.
- Assertions live in tests, or in fixtures for "page is ready" checks (see `page-objects.md`). Checks used in more than one place come from the assertion classes in `src/assertions/` (see `assertions.md`).

## Waiting

- Use only web-first assertions: `expect(locator).to_have_text(...)`, `expect(page).to_have_url(...)`. They retry until the timeout.
- Never use `time.sleep`, `page.wait_for_timeout` or `wait_for_load_state("networkidle")`. Ruff bans `time.sleep`; the other two are banned by this rule.
- Default timeouts are short (actions 10 s, `expect` 5 s, set in `tests/conftest.py`). Do not raise them inside a test. To test slow responses, start the app with `HOTEL_LATENCY_MS`.

## Parallel safety (`pytest -n auto`)

All workers share **one** running Hotel app and its in-memory store. Every test must pass when run alone, in any order, and next to any other test.

- **Independent tests, even inside one file.** `--dist=loadfile` keeps a file on one worker in order, which hides order dependencies. Never rely on data or state left by another test.
- **Unique data.** Get every room number, guest name and similar value from a factory that makes it unique, for example `"R-" + uuid4().hex[:8]` (room numbers allow at most 10 characters of letters, digits and `-`). Do not use hard-coded numbers like `"101"`, counters or timestamps.
- **No hard-coded ids.** Room and booking ids come from counters shared by all workers. For a 404 test, create an entity, delete it, and use its id.
- **Never assert on global state.** Other workers add and delete rooms at the same time. Check only the entities your test created: "my room is in the list", "my room is gone". Never check the total row count or `len(rooms)`.
- **Clean up what you create, even on failure.** Register each created entity in a fixture finalizer (`yield`, then delete). Delete bookings before their room: deleting a room that has bookings returns 409. Cleanup ignores 404, because the test may already have deleted the entity.
- **One fresh browser context per test** (the pytest-playwright default). Never share a `page` or `context` across tests with a wider fixture scope.
- **Auth.** Log in through the API, not the login form. A session-scoped fixture gets a token per worker through `LoginApi` (and disposes its request context right after), adds it as the `token` cookie to each fresh context with `url=settings.base_url`, and revokes it through `LogoutApi` at teardown. The cookie belongs to one exact host, so `localhost` and `127.0.0.1` are not interchangeable: always browse the same base URL. Test the login form itself only in the login tests.
- **Logout invalidates the token in the cookie.** `POST /api/auth/logout` deletes only the token sent in the `token` cookie, and then that token fails for every client that holds it. A test that logs out (UI or API) must first log in with its own fresh token, never the shared one.
- A logout sent with only an `Authorization: Bearer` header still returns `{"ok": true}` but leaves the token valid. Tests that check invalidation must send the cookie. Treat the Bearer-only behaviour as a known app finding, not as something to rely on.
- **No shared files.** If a test writes a file (for example a `storage_state`), put `worker_id` or `tmp_path` in its path so workers do not overwrite each other.
- **No global app settings.** Tests must not change things that affect other workers, such as admin credentials or `HOTEL_LATENCY_MS`. Such tests need their own app instance and a separate run.
