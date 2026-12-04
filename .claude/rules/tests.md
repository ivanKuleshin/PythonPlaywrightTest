---
paths:
  - "tests/**/*.py"
---

# Test conventions

- Every test function has a docstring. Put the opening and closing `"""` on their own lines, with a short description of what the test checks between them, like this:

  ```python
  def test_create_room(api: HotelApi) -> None:
      """
      Test that POST /api/rooms creates a room
      """

      room: dict = api.create_room(a_room())
  ```

- Insert a blank line between the docstring and the first line of test code.
- Use web-first `expect()` assertions; never `time.sleep` or fixed waits.
- Tests contain no raw selectors and no raw HTTP calls: use page objects (`src/pages/`) and the API client.
- Create the data a test needs through factories, and clean it up afterwards.
