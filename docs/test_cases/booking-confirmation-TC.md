# Booking confirmation page: manual test cases

Derived from black-box exploration through the UI on 2026-12-25.

Environment: working tree at commit `1e9cdd7`, Chromium 159.0.8154.113,
viewport 1200x661, light color scheme. The app was already running; the
running server's exact revision was not independently verified.

## What the feature does (observed)

- A booking opens a confirmation page with its reference, guest, room, dates,
  nights and total. The reference can be copied.
- The page can be opened again directly and reflects a staff edit. An unknown
  reference shows `Booking not found`.
- The guest can cancel an eligible booking. Cancellation and its deadline have
  separate cases in [booking-cancel-TC.md](booking-cancel-TC.md).

## Reference values

| Item | Value |
|---|---|
| Room A | A uniquely numbered Double room, $125 per night |
| Room B | A different uniquely numbered Twin room, $90 per night |
| D1 | A future date at least 7 days after the server's today |
| Reference | `HD-` followed by 6 uppercase letters or digits |

## Common preconditions

- The app runs at `http://127.0.0.1:8765`. Use a signed-out browser unless a
  case says otherwise.
- Use uniquely named rooms and guests. Delete only the test data created by
  the case, never other people's data.

## Index

| ID | Title | Priority | Suite |
|---|---|---|---|
| TC-CONFIRM-001 | Confirmation shows booking details and total | High | smoke |
| TC-CONFIRM-002 | Copy the reference | High | smoke |
| TC-CONFIRM-003 | Open the confirmation again | Medium | regression |
| TC-CONFIRM-004 | Book another room returns to search | Medium | regression |
| TC-CONFIRM-005 | Unknown reference | High | regression |
| TC-CONFIRM-006 | Staff edit is reflected on confirmation | Medium | regression |

---

## TC-CONFIRM-001: Confirmation shows booking details and total

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README |
| Automation | Partly automated: `tests/ui/bookings_page/test_booking_flow.py::test_guest_books_a_room_and_sees_the_confirmation` checks the details except the total and room type |

### Preconditions

- Room A is free from D1 to D1+2.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | As a guest, book room A for `M Guest`, D1 to D1+2 | The browser opens `/booking/<reference>` with heading `Booking confirmed`. |
| 2 | Read the confirmation | Reference has the stated format; Guest is `M Guest`; Room is room A's number and `Double`; Check-in is D1; Check-out is D1+2; Nights is `2`; Total is `$250`. |
| 3 | Inspect the actions | `Copy reference`, `Cancel booking` and `Book another room` are present. |

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-CONFIRM-002: Copy the reference

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README |
| Automation | Partly automated: `tests/ui/bookings_page/test_booking_flow.py::test_copy_reference_confirms_the_copy` uses a clipboard stub |

### Preconditions

- Create a booked stay and open its confirmation page. Allow clipboard access if the
  browser asks.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click `Copy reference` | Status `Copied!` appears. |
| 2 | Paste into a text field | The pasted text exactly matches the reference shown on the page. |

### Postconditions / cleanup

- Delete the booking and its room.

---

## TC-CONFIRM-003: Open the confirmation again

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README; observed reload |
| Automation | Not automated |

### Preconditions

- A booked stay for `M Guest` in room A is confirmed for D1 to D1+2. Note its reference.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/booking/<reference>` directly while signed out | `Booking confirmed` and the same reference, guest, room, dates, `2` nights and `$250` total are shown. |
| 2 | Reload | The same confirmation and details remain. |

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-CONFIRM-004: Book another room returns to search

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Automation | Not automated |

### Preconditions

- Open a booked stay's confirmation page.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click `Book another room` | The browser opens `/`, with heading `Hotel Demo` and the room search. |

### Postconditions / cleanup

- Delete the booking and its room.

---

## TC-CONFIRM-005: Unknown reference

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Partly automated: `tests/ui/bookings_page/test_booking_flow.py::test_unknown_booking_reference_shows_booking_not_found` checks the heading |

### Preconditions

- Choose a reference known not to exist, for example `HD-NOTTHERE`.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/booking/<unknown reference>` | HTTP 404; heading `Booking not found`; no booking details, copy or cancel button. `Book another room` is available. |
| 2 | Click `Book another room` | The browser opens `/` and shows the room search. |

---

## TC-CONFIRM-006: Staff edit is reflected on confirmation

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README; observed updated total |
| Automation | Not automated |

### Preconditions

- Room A has a booking for `M Original` from D1 to D1+2. Note its reference.
- Room B is free from D1+4 to D1+7. A staff session is available separately.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | As staff, edit the booking to `M Edited`, room B, D1+4 to D1+7, and save | The staff row shows the new guest, room and dates; status `Booking for M Edited updated`. |
| 2 | Open the original confirmation link | The reference is unchanged. Guest is `M Edited`, Room is room B and `Twin`, the new dates are shown, Nights is `3`, and Total is `$270`. |

### Postconditions / cleanup

- Delete the booking and both rooms.

---

## Suspected defects

None found in the confirmation-page features above. The separate
[cancellation cases](booking-cancel-TC.md) record their own findings.

## Not covered / open questions

- Clipboard denial or failure, request failures while loading a confirmation,
  browser Back/Forward and changes in another open tab were not checked here.
- Keyboard navigation, focus, screen-reader announcements, narrow layout and
  dark-theme readability were not checked here; cancellation has separate
  keyboard and visual cases.
- WebKit and real mobile devices were not explored. The automated coverage
  notes describe test code, not test results from this session.
