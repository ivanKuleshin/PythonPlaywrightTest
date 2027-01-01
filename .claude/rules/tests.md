---
paths:
  - "tests/**/*.py"
---

# Test conventions

## Format

- Every test function has a docstring. Put the opening and closing `"""` on their own lines, with a short description of what the test checks between them, like this:

  ```python
  def test_create_room(api_request: APIRequestContext, auth_token: str) -> None:
      """
      Test that POST /api/rooms creates a room
      """

      room: RoomResponse = RoomClient(api_request).create_room(RoomBuilderApi().build(), auth_token)
  ```

- Insert a blank line between the docstring and the first line of test code.
- Mark the parts of every test body with the bare comments `# Given`, `# When` and `# Then`, with no description. Leave out `# Given` when there is no setup in the test body (a fixture did it). `# Then` holds only assertions. Separate the blocks with a blank line.
- An assertion in `# Given` is allowed when it verifies a prerequisite needed to proceed.
- Put tests in the folder for their layer: `tests/api/`, `tests/ui/` or `tests/e2e/`. The folder sets the `api`, `ui` or `e2e` marker automatically (`tests/conftest.py`); add `smoke` or `regression` by hand. Markers are strict: an unregistered marker fails the run.
- A fixture that opens a page and returns its page object (`about_page`) goes in `tests/fixtures/pages_fixtures.py`, not in a test file, even if only one file uses it. It only opens the page and checks that it is ready; checks that matter to one test stay in that test. Use it instead of repeating `AboutPage(page)` and `open()`, unless the test must create data before the page opens. Any other setup used by one test stays in that test's `# Given` or `# When`; do not make a fixture for it. Reach Playwright's `Page` through the page object (`about_page.page`); do not request `page` only for that. A fixture that depends on `login_page` returns the value with `return`, not `yield`, because `open_login_page`, which it builds on, already signs out after the test. A fixture with cleanup of its own still uses `yield`.
- Request a fixture as a parameter only when the test uses its value. When the test needs only the fixture's side effect (for example `api_admin_rooms_page` to sign in), do not add an unused parameter; use `@pytest.mark.usefixtures("api_admin_rooms_page")` instead. Setup and cleanup run the same way in both cases.

  ```python
  @pytest.mark.smoke
  @pytest.mark.usefixtures("api_admin_rooms_page")
  def test_signed_in_user_sees_logout_and_rooms_on_contact_page(page: Page) -> None:
  ```

## Fixture names

- A fixture that creates data through the API has the `api_` prefix and is named after what it gives the test: `api_room`, `api_booking` (a booking, not a room), `api_receptionist` (a `UserModel`: id, username and password). There are no factory fixtures: use the steps (see Steps).
- A fixture that only builds data, without creating it, ends in `_data` (`room_data`).
- Fixtures that open pages have no prefix when they sign in through the form (`admin_rooms_page`), and the `api_` prefix when they sign in through the API (`api_admin_rooms_page`). A steps fixture ends in `_steps_api` (`room_steps_api`).

## Steps

Data is prepared and cleaned up by steps classes (`src/api/steps/`, one per domain). A test gets them from the fixtures in `tests/fixtures/api_fixtures.py`:

| Fixture | Methods | Cleanup |
|---|---|---|
| `room_steps_api` | `create_room()`, `track_room(number)` | the rooms and all their bookings |
| `booking_steps_api` | `create_booking(room_id)` | with the room, so book only rooms of `room_steps_api` |
| `user_steps_api` | `create_user()`, `disable_user(user_id)`, `track_user(username)` | the users |
| `contact_steps_api` | `track_message(sender_name)` | the messages |

- `track_*` registers data the test adds through the UI.
- `api_room`, `api_booking` and `api_receptionist` are thin fixtures over the steps, for data that must exist before a page is opened.
- Need a second room, booking or user? Call the steps in the test body. Never write two fixtures with the same body.
- Add a method to the steps only when a test needs it. The call a test is checking stays a client call in the test, not a step.
- After creating data that the test checks on the page, call `reload()` on the page object and wait for the new row in `# Given`.

```python
def test_edit_to_existing_room_number_is_rejected(
    api_room: RoomResponse, room_steps_api: RoomStepsApi, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that an exact duplicate room number is rejected without changing either room
    """

    # Given
    other_room: RoomResponse = room_steps_api.create_room()
    api_admin_rooms_page.reload()
    expect(api_admin_rooms_page.get_row(other_room.number)).to_have_count(1)
```

## Parametrized tests

- Give every case a readable `id` with `pytest.param(..., id="wrong-password")`, so a failure names the case instead of showing `username0-password0`.
- Put an expected value (such as an error message) in a named constant. Where it lives depends on how many places use it:
  - Used by one test only: a local constant inside that test, in the `# Given` block. Do not move it to the top of the file.
  - Used by several tests in one file: a constant at the top of the file, with the `_` prefix.
  - Used by several files: a constant in `src/constants/`.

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

- Tests contain no raw selectors and no raw HTTP calls. UI goes through page objects (`src/pages/`), API through the typed client (`src/api/`), data through builders (`src/data_builders/`), mocks through the mock clients (`src/api/mocks/`, see `mocks.md`). No `page.route` in tests.
- Tests are an independent oracle: never import from `hotel_app`. Copy spec values (room types, limits) from `hotel_app/README.md` into `src/constants/`.
- Assertions live in tests, or in fixtures for "page is ready" checks (see `page-objects.md`). Checks used in more than one place come from the assertion classes in `src/assertions/` (see `assertions.md`).
- **Group assertions by type.** Keep direct Playwright `expect(...)` checks together and custom assertion-class calls together; do not alternate between them.

  ```python
  # Anti-pattern: custom and Playwright assertions are interleaved.
  rooms.has_status(message)
  expect(admin_rooms_page.error).to_be_empty()
  rooms.has_room_row(expected_row)
  expect(admin_rooms_page.add_button).to_be_enabled()

  # Grouped assertions.
  expect(admin_rooms_page.error).to_be_empty()
  expect(admin_rooms_page.add_button).to_be_enabled()

  rooms.has_status(message)
  rooms.has_room_row(expected_row)
  ```

## Waiting

- Use web-first assertions for page state: `expect(locator).to_have_text(...)`, `expect(page).to_have_url(...)`. They retry until the timeout. The shared room-row assertion waits for exact values in their cells, then reads the row once and compares the actual and expected `RoomRowModel`.
- Never use `time.sleep`, `page.wait_for_timeout` or `wait_for_load_state("networkidle")`. Ruff bans `time.sleep`; the other two are banned by this rule.
- Default timeouts are short (actions 10 s, `expect` 5 s, set in `src/config.py`). Do not raise them inside a test. To test slow responses, start the app with `HOTEL_LATENCY_MS`.

## Pitfalls

Mistakes that pass on a fast machine and fail on a slow one. Check each when you write or review a test.

- **A snapshot after a partial signal.** A status message, a closed dialog or an existing row does not mean the page has finished updating. The Hotel app shows "Room R-1 updated" first and reloads the table afterwards, so for a moment the message is new and the row is old. Wait for the new value itself, then read once.

  ```python
  # Wrong: the old row already satisfies the count, so the snapshot can still be the old row.
  expect(rooms_page.get_row(number)).to_have_count(1)
  assert rooms_page.get_row_model(number) == expected

  # Right: wait (with retries) for the new price in its cell, then read.
  expect(rooms_page.get_room_cell(number, RoomColumn.PRICE)).to_have_text(expected.price)
  assert rooms_page.get_row_model(number) == expected
  ```

- **A check that is already true.** If the condition holds before the action (a count of 1 that does not change, an empty error text, a "no rooms available" message that is also shown on load), the check proves nothing about the action. Make the checked value change, or wait for the response the action causes.
- **A click that sends a request.** When the result depends on the server, wait for that one response (`page.expect_response`) in the page object, as `HomePage.search()` does. Do not rely on the next assertion happening to be late enough.
- **A one-time read.** `assert`, `inner_text()` and `all_inner_texts()` read once and never retry. Use them only after a web-first `expect(...)` has shown that the page is ready.
- **Fixing it by waiting longer.** A `sleep`, a higher timeout or a retry hides the race and slows every run. Find the signal the page gives when the update is done.

## Browsers

- Every test runs on every supported browser (Chromium and WebKit), one browser per run, chosen with `--browser` (`chromium` by default). See the cross-browser strategy in `AGENTS.md`.
- Every test also runs on the emulated phones (`--device`, see Mobile emulation in `AGENTS.md`). Never branch on the device in a test; put a layout difference in the page object. Add a new page to `tests/ui/test_layout.py`.
- Never mark a test with `@pytest.mark.only_browser(...)` or `skip_browser`, and never branch on `browser_name` in a test. Prefer fixing cross-browser failures. A documented known failure may instead use a strict, browser-specific `xfail`, so it still runs and an unexpected pass is noticed.
- Apply a known-issue marker only to the affected test or parameter case. Keep its reason and condition in `../../src/api/constants/known_issues.py`; restrict `raises` to the known failure so unrelated failures are not hidden. The focus markers use `assert_focused` for this distinction and apply only to macOS WebKit. Markers for app defects (a failed request with no message, a button that stays enabled while sending) apply everywhere and use `assert_error_shown` and `assert_disabled_while_sending`.

## Parallel safety (`pytest -n auto`)

All workers share **one** running Hotel app and its in-memory store. Every test must pass when run alone, in any order, and next to any other test.

- **Independent tests, even inside one file.** `--dist=loadfile` keeps a file on one worker in order, which hides order dependencies. Never rely on data or state left by another test.
- **Unique data.** Get every room number, guest name and similar value from a builder that makes it unique, for example `"R-" + uuid4().hex[:8]` (room numbers allow at most 10 characters of letters, digits and `-`). Do not use hard-coded numbers like `"101"`, counters or timestamps.
- **No hard-coded ids.** Room and booking ids come from counters shared by all workers. For a 404 test, create an entity, delete it, and use its id.
- **Never assert on global state.** Other workers add and delete rooms at the same time. Check only the entities your test created: "my room is in the list", "my room is gone". Never check the total row count or `len(rooms)`.
- **Clean up what you create, even on failure.** Register each created entity in a fixture finalizer (`yield`, then delete). Delete bookings before their room: deleting a room that has bookings returns 409. Cleanup ignores 404, because the test may already have deleted the entity.
- **One fresh browser context per test** (the pytest-playwright default). Never share a `page` or `context` across tests with a wider fixture scope.
- **Auth in UI tests.** The test's main check decides how it signs in. Every test gets a login of its own, so never share a token or a signed-in `page` between tests, and never inject a cookie. The cookie belongs to one exact host, so `localhost` and `127.0.0.1` are not interchangeable: always browse the same base URL.

  | Main check | Folder | Fixtures | Sign-in | Sign-out after the test |
  |---|---|---|---|---|
  | Login, logout or session | `tests/ui/login_page/` | `login_page`, `open_login_page`, `admin_rooms_page`, `receptionist_rooms_page` | the form | `AuthClient.logout` |
  | Anything else | the page's folder | `api_admin_rooms_page`, `api_receptionist_rooms_page`, `api_admin_bookings_page`, `api_admin_users_page` | `AuthClient.login` through the browser context | `AuthClient.logout` |

- **Sessions.** `login_page`, the role fixtures built on it and the `api_*_page` fixtures use the test's own tab, so `page` and `context` are the same session as `admin_rooms_page.page`.
- **Several signed-in users.** Call the `open_login_page` factory once per extra user (for example, a fixture that signs in an admin while the test's own tab belongs to another user). Each call opens a new browser context, which `page` and `context` do not reach: use the returned page object's `.page` and `.page.context`. `new_session=False` means the test's own tab; only `login_page` needs it.
- **Sign-out cleanup is always through the API.** It only releases the token, so it does not click "Log out": a test checks its own feature, and the logout button is covered by the logout tests in `tests/ui/login_page/`. `open_login_page` (which `login_page` builds on) and the `api_*_page` fixtures send the `token` cookie of each session to `AuthClient.logout`; a test that already logged out has no cookie, so nothing is sent. A test that signs in must use one of these fixtures, or its token stays valid in the app.
- **`auth_token` is for API calls.** The session-scoped `auth_token` fixture gets one token per worker through `AuthClient.login` and revokes it at the end. Use it for API requests, not for UI tests, and never log it out or put it in a browser context that a test signs out of.
- **Logout invalidates the token in the cookie.** `POST /api/auth/logout` deletes only the token sent in the `token` cookie, and then that token fails for every client that holds it. Each UI test has its own login, so a test may log out freely. Never send the shared `auth_token` to logout.
- A logout sent with only an `Authorization: Bearer` header still returns `{"ok": true}` but leaves the token valid. Tests that check invalidation must send the cookie. Treat the Bearer-only behaviour as a known app finding, not as something to rely on.
- **No shared files.** If a test writes a file (for example a `storage_state`), put `worker_id` or `tmp_path` in its path so workers do not overwrite each other.
- **Tests that need an empty room table.** Mark them `@pytest.mark.regression` and `@pytest.mark.empty_state` (decorators, not `pytestmark`). Call `room_mock.show_only(...)` with the test's own room numbers, so the page shows only those real rooms (none before the test adds one). Writes and cleanup still go to the app. Table row counts are safe to assert on this isolated view, and the tests run with the main parallel suite.
- **No global app settings.** Tests must not change things that affect other workers, such as admin credentials or `HOTEL_LATENCY_MS`. Such tests need their own app instance and a separate run.
