# Room details and booking: manual test cases

Derived from black-box exploration through the UI on 2026-12-25.

Environment: app commit `1655755` with concurrent uncommitted app changes, Chromium
159.0.8154.113, viewport 1200x661, light color scheme. The running app restarted during
exploration; the cases below describe what was checked, not a fixed app revision.

## What the feature does (observed)

- A room page shows the room's details and a booking form. Dates in the address fill the form;
  without them the date fields are empty.
- A valid booking opens a confirmation page. Invalid input and overlapping dates show an error.
- Dates outside the room's Available from / to show an error; see [rooms](rooms-TC.md) TC-ROOMS-031 and 033.
- Room numbers are looked up without regard to letter case. An unknown number shows "Room not
  found" and a link back to search.

## Reference values

| Item | Value |
|---|---|
| Example room | Unique number `M-R...`, Suite, $250 per night, max 4 guests, accessible |
| Description | `A quiet test room.` |
| Amenities | Wi-Fi, TV, Sea view |
| Dates | D1 and D1+2: two future dates, at least 7 days after the server's today |
| Overlap error | `room is already booked for these dates` |
| Past check-in error | `checkin must not be in the past` |

## Common preconditions

- The app runs at `http://127.0.0.1:8765`. Use a signed-out browser with empty storage unless
  the case says otherwise.
- Each case has its own room and bookings, with unique numbers and guest names. D1 is in the
  future according to the server's local date.
- Delete only the bookings and rooms created by the case. Do not clear the shared app data.

## Index

| ID | Title | Priority | Suite |
|---|---|---|---|
| TC-DETAILS-001 | Show room details and booking form | High | smoke |
| TC-DETAILS-002 | Open a room without dates | Medium | regression |
| TC-DETAILS-003 | Dates in the address fill the booking form | High | smoke |
| TC-DETAILS-004 | Room lookup ignores letter case | Medium | regression |
| TC-DETAILS-005 | Unknown room and Back to search | High | regression |
| TC-DETAILS-006 | Book an available room | High | smoke |
| TC-DETAILS-007 | Overlapping dates are rejected | High | regression |
| TC-DETAILS-008 | Guest name length is rejected outside the limits | Medium | regression |
| TC-DETAILS-009 | Check-out on check-in day is rejected | High | regression |
| TC-DETAILS-010 | Past check-in is rejected | High | regression |
| TC-DETAILS-011 | Missing dates give a useful error | Medium | regression |
| TC-DETAILS-012 | A name containing only spaces is rejected | Medium | regression |
| TC-DETAILS-013 | Booking network failure gives feedback | High | regression |
| TC-DETAILS-014 | Double-click sends only one booking request | Medium | regression |
| TC-DETAILS-015 | Room with no description or amenities | Low | regression |
| TC-DETAILS-016 | Guest names at the length limits | Medium | regression |
| TC-DETAILS-017 | Guest name with markup is shown as text | Medium | regression |

---

## TC-DETAILS-001: Show room details and booking form

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README; observed labels |
| Automation | Not automated |

### Preconditions

- Create the example room from Reference values.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/rooms/{number}` for the room | Heading `Room {number}`; Type `Suite`, Price `$250 / night`, Max guests `4`, Accessible `Yes`, description `A quiet test room.` |
| 2 | Look at Amenities | Wi-Fi, TV and Sea view are listed. |
| 3 | Look below the details | "Book this room", Guest name, Check-in, Check-out and "Book now" are shown. |

### Postconditions / cleanup

- Delete the room.

---

## TC-DETAILS-002: Open a room without dates

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Observed |
| Automation | Not automated |

### Preconditions

- A room exists.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/rooms/{number}` without query parameters | Guest name, Check-in and Check-out are empty; no booking error is shown. |

### Postconditions / cleanup

- Delete the room.

---

## TC-DETAILS-003: Dates in the address fill the booking form

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README |
| Automation | Partly automated: `tests/ui/bookings_page/test_booking_flow.py::test_room_page_prefills_the_dates_from_the_address` checks the dates, not the empty guest field |

### Preconditions

- A room exists; use D1 and D1+2.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/rooms/{number}?checkin={D1}&checkout={D1+2}#book` | Check-in is D1, Check-out is D1+2 and Guest name is empty. |

### Postconditions / cleanup

- Delete the room.

### Notes

- The Home page's Book link is covered separately by TC-HOME-015.

---

## TC-DETAILS-004: Room lookup ignores letter case

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Automation | Automated: `tests/ui/rooms_page/test_room_lookup.py::test_public_room_page_accepts_number_in_another_case` |

### Preconditions

- A room exists with a unique number containing uppercase letters.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open its room address using lowercase letters | The page opens successfully and the heading uses the stored room number. |

### Postconditions / cleanup

- Delete the room.

---

## TC-DETAILS-005: Unknown room and Back to search

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Partly automated: `test_unknown_room_number_shows_room_not_found` in `tests/ui/bookings_page/test_booking_flow.py` checks the heading and absence of the booking button; it does not check the link or HTTP status |

### Preconditions

- Choose a room number that does not exist.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/rooms/{unknown number}` | HTTP 404, heading "Room not found", "Back to search" link, no booking form. |
| 2 | Click "Back to search" | Home opens at `/` with heading "Hotel Demo". |

---

## TC-DETAILS-006: Book an available room

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README |
| Automation | Partly automated: `test_guest_books_a_room_and_sees_the_confirmation` in `tests/ui/bookings_page/test_booking_flow.py` checks the confirmation except the total |

### Preconditions

- Create the example room, with no booking on D1 to D1+2.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open the room with D1 and D1+2 in the address and enter guest name `M Guest` | Both dates and the guest name are shown in the form. |
| 2 | Click "Book now" | `/booking/{reference}` opens with "Booking confirmed", a reference, guest `M Guest`, the room number and Suite, D1, D1+2, 2 nights and total `$500`. |

### Postconditions / cleanup

- Delete the booking and room. Confirmation-page cancellation has separate cases in `booking-cancel-TC.md`.

---

## TC-DETAILS-007: Overlapping dates are rejected

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Partly automated: `tests/ui/bookings_page/test_booking_flow.py::test_booking_overlapping_dates_shows_an_error` checks the error and URL, not the retained field values |

### Preconditions

- A room has a booking for D1 to D1+2.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open the room, enter a different guest and D1 to D1+2, then click "Book now" | The room page stays open and shows `room is already booked for these dates`; the entered values stay. |

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-DETAILS-008: Guest name length is rejected outside the limits

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README (2–60 characters); observed error text |
| Technique | Boundary values |
| Automation | Not automated |

### Preconditions

- A room exists and is available for D1 to D1+2.

### Test data

| Guest name | Error |
|---|---|
| Empty or `A` | `String should have at least 2 characters` |
| 61 `A` characters | `String should have at most 60 characters` |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | For each row, enter the name and dates, then click "Book now" | The listed error appears; the page and entered dates remain. |

### Postconditions / cleanup

- Delete the room.

---

## TC-DETAILS-009: Check-out on check-in day is rejected

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README (date order); observed error text |
| Automation | Not automated |

### Preconditions

- A room exists; D1 is a future date.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter `M Guest`, D1 for both dates and click "Book now" | The page stays open and shows `Value error, checkout must be after checkin`; the input stays. |

### Postconditions / cleanup

- Delete the room.

---

## TC-DETAILS-010: Past check-in is rejected

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Not automated |

### Preconditions

- A room exists. Choose two consecutive dates before the server's today.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter `M Guest`, the past dates and click "Book now" | The page stays open and shows `checkin must not be in the past`; the input stays. |

### Postconditions / cleanup

- Delete the room.

---

## TC-DETAILS-011: Missing dates give a useful error

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Judgment: the visitor should be told which fields to fix |
| Automation | Not automated |

### Preconditions

- A room exists; open its address without date parameters.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter `M Guest`, leave both dates empty and click "Book now" | The page stays open and a clear error identifies both missing dates. |

### Notes

- Currently fails: see "Missing dates show technical errors" below.

### Postconditions / cleanup

- Delete the room.

---

## TC-DETAILS-012: A name containing only spaces is rejected

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Judgment: a booking needs a visible guest name |
| Automation | Not automated |

### Preconditions

- A room is available for D1 to D1+2.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter two spaces as Guest name, enter D1 and D1+2 and click "Book now" | The page stays open and asks for a guest name; no booking is created. |

### Notes

- Currently fails: see "A blank-looking guest name is accepted" below.

### Postconditions / cleanup

- Delete any booking created by the attempt, then delete the room.

---

## TC-DETAILS-013: Booking network failure gives feedback

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | Judgment: a failed action must be visible to the visitor |
| Automation | Automated: `test_failed_guest_booking_shows_an_error` (`tests/ui/bookings_page/test_booking_flow.py`), strict xfail while the app shows no message |

### Preconditions

- A room is available for D1 to D1+2. The browser can block `POST /api/bookings`.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter a guest and the dates, block the booking request and click "Book now" | A visible error explains that booking failed; the entered values stay and "Book now" is enabled. |

### Notes

- Currently fails: see "A failed booking request is silent" below.

### Postconditions / cleanup

- Unblock the request; delete the room.

---

## TC-DETAILS-014: Double-click sends only one booking request

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Judgment: repeated submission should not create competing requests |
| Automation | Automated (step 1): `test_double_click_on_book_now_sends_one_booking` (`tests/ui/bookings_page/test_booking_flow.py`), strict xfail while the button stays enabled. Step 2 is not automated |

### Preconditions

- A room is available for D1 to D1+2. Use browser request interception to hold the booking
  requests and return a simulated error, so no booking is created.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Fill valid details, hold the booking request and double-click "Book now" | Only one `POST /api/bookings` is sent while the first request is pending. |
| 2 | Release the held request with an error response | "Book now" is enabled. |

### Notes

- Currently fails: two requests were observed. The responses were simulated; no duplicate
  real booking was created or claimed.

### Postconditions / cleanup

- Remove request interception; delete the room.

---

## TC-DETAILS-015: Room with no description or amenities

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | README (optional fields); observed display |
| Automation | Not automated |

### Preconditions

- A non-accessible test room exists with an empty description and no amenities.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open the room | Accessible is `No`; Description is `—`; the Amenities list is empty and the booking form is shown. |

### Postconditions / cleanup

- Delete the room.

---

## TC-DETAILS-016: Guest names at the length limits

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Technique | Boundary values |
| Automation | Not automated |

### Preconditions

- A room is available for a future one-night stay. Use a separate available date for each row.

### Test data

| Guest name | Length |
|---|---|
| `Ab` | 2 |
| 60 `A` characters | 60 |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | For each row, enter the guest name and available dates, then click "Book now" | "Booking confirmed" opens and Guest shows the full name entered. |

### Postconditions / cleanup

- Delete both bookings and the room.

---

## TC-DETAILS-017: Guest name with markup is shown as text

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Observed |
| Automation | Not automated |

### Preconditions

- A room is available for a future one-night stay.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter guest name `<b>X</b> O'Brien 😀`, enter available dates and click "Book now" | "Booking confirmed" opens and Guest displays the exact name as plain text, including `<b>` and `</b>`. |

### Postconditions / cleanup

- Delete the booking and room.

---

## Suspected defects

### A blank-looking guest name is accepted

- **Severity:** Medium
- **Steps:** Enter two spaces as the guest name and valid available dates; book.
- **Expected:** Ask for a visible guest name (judgment; the README only states a 2–60 character limit).
- **Actual:** The booking is confirmed and the Guest value appears blank.
- **Related case:** TC-DETAILS-012

### Missing dates show technical errors

- **Severity:** Low
- **Steps:** Enter a guest name, leave both dates empty and book.
- **Expected:** Identify the missing dates in understandable language.
- **Actual:** The page shows `Input should be a valid date or datetime, input is too short` twice,
  without field names.
- **Related case:** TC-DETAILS-011

### A failed booking request is silent

- **Severity:** High
- **Steps:** Fill valid booking details, block `POST /api/bookings`, and click "Book now".
- **Expected:** Show a failure and allow retry.
- **Actual:** The page keeps the input but shows no error; the console reports `Failed to fetch`.
- **Related case:** TC-DETAILS-013

### A double-click sends two booking requests

- **Severity:** Medium
- **Steps:** Hold `POST /api/bookings` and double-click "Book now".
- **Expected:** One request while the first is pending.
- **Actual:** Two requests were observed; the button remained enabled. Responses were simulated.
- **Related case:** TC-DETAILS-014

## Not covered / open questions

- Non-Latin guest names, check-out before check-in, back-to-back stays and a retry after a
  network failure were not verified here.
- Changes in another tab, keyboard access, visual focus, narrow layout and dark-theme readability
  were not checked.
- The search-to-room link is covered in `home-TC.md`; cancellation is covered separately in
  `booking-cancel-TC.md`.
