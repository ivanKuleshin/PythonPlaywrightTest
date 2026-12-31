---
paths:
  - "src/assertions/**/*.py"
---

# Reusable assertions

- One class per page (per role when the page differs by role), in `src/assertions/<page>_assertions.py` (`RoomsPageAssertions`). It takes the page object in `__init__` and normally checks it with web-first `expect(...)`.
- **Compare models for structured page data.** Build the expected model independently with a test data builder, read the actual model through the page object, and compare the two in an assertion. Do not convert a row or another structured component into a raw list of strings for `to_have_text(...)`. For collections, use lists of models rather than lists of raw cell texts. Never build the expected model from the page being checked.
- **Before reading a model after a UI change, wait for the expected new value in the specific element or cell with a web-first assertion.** The wait must not pass against the old UI. A success message or API response can confirm the save, but not that the new value is displayed. Read and compare the model after that wait: a model read is a snapshot, and the comparison does not retry.

  Example anti-pattern for a room row: building an unstructured list to check its cell texts:

  ```python
  expected: list[str | re.Pattern[str]] = [
      room.number,
      room.type,
      f"${room.price}",
      "Yes" if room.accessible else "No",
      room.max_guests,
      ", ".join(room.amenities) if room.amenities else "—",
      re.compile(r"^Edit\s*Delete$"),
  ]
  expect(admin_rooms_page.get_row_cells(room.number)).to_have_text(expected)
  ```

  Instead, build the expected model and compare it with the actual model. Apply the same approach to structured data on other pages:

  ```python
  # In a test, build the expected model from the room being created.
  # Given
  room: RoomForm = RoomBuilderUi().build()
  expected: RoomRowModel = RoomRowBuilderUi(room).build()
  room_steps_api.track_room(room.number)

  # When
  admin_rooms_page.add_room(room)

  # Then
  rooms: AdminRoomsPageAssertions = AdminRoomsPageAssertions(admin_rooms_page)
  rooms.has_status(_MESSAGE_ROOM_ADDED.format(number=room.number))
  rooms.has_room_row(expected)

  # Inside the assertion, after waiting for the row and its cells:
  actual: RoomRowModel = self.rooms_page.get_row_model(expected.number)
  assert actual == expected
  ```

- Methods are named for what they check (`has_header`, `has_empty_form`, `has_admin_view`) and group related checks. `is_ready()` is the "page is ready" check that the fixture calls.
- A check needed in more than one place (a fixture and a test, or two tests) goes here. Do not copy `expect(...)` blocks between files.
- No selectors: use the locators of the page object. No clicks or navigation: assertion classes only read.
- Expected texts that other files need (such as `TABLE_HEADERS`) are module constants here.
- Keep assertion classes as instances bound to one page object, not static methods: a test then makes several checks without repeating the page. Name the local variable after the page with the `_page` suffix (`rooms_page`, `login_page`), never `page`, which means Playwright's `Page`.
- A check shared by several pages (the header on every page, a visible-and-enabled button) goes in one place, not in each page's class: a function in `src/assertions/common_assertions.py`, or an assertion class for the component (`HeaderAssertions`) that the page classes use. Page classes call it instead of repeating the `expect(...)` lines.
- Fixtures call `is_ready()`; tests call the specific checks. A new test that needs a check which exists in a fixture or another test reuses the method rather than writing a second copy.
