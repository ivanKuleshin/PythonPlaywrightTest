# Staff bookings page: manual test cases

Derived from black-box exploration through the UI on 2026-12-25.

Environment: working tree at commit `1e9cdd7`, Chromium 159.0.8154.113,
viewport 1200x661, light color scheme. The app was already running; the
running server's exact revision was not independently verified.

## What the feature does (observed)

- Staff can add bookings, filter the table by room, and edit or cancel bookings.
- The table shows the guest, room number, dates, nights, status and actions.
- Staff cancellation of a booked stay removes it. A guest-cancelled stay remains
  in the table until staff delete it; see [guest cancellation](booking-cancel-TC.md).
- Validation and conflict errors appear on the form or in the edit dialog.
- Dates outside the room's Available from / to are a conflict; see [rooms](rooms-TC.md) TC-ROOMS-031 and 033.

## Reference values

| Item | Value |
|---|---|
| Room A | A uniquely numbered Double room, for example `M-B731` |
| Room B | A different uniquely numbered Twin room, for example `M-B732` |
| D1 | A future date at least 7 days after the server's today |
| A three-night stay | D1 to D1+3, check-out exclusive |
| Room option | `Room <number> (<type>)` |
| Overlap error | `room is already booked for these dates` |

## Common preconditions

- The app is running at `http://127.0.0.1:8765`. Sign in as an administrator
  and open `/admin/bookings` unless a case says otherwise.
- Use uniquely named rooms and guests. Each case creates only the data it needs
  and checks its own rows, not the total number of bookings.
- Delete the case's bookings and rooms after the case. Never clear the shared
  app store or remove another person's data.

## Index

| ID | Title | Priority | Suite |
|---|---|---|---|
| TC-BOOKINGS-001 | Page controls and a booking row | High | smoke |
| TC-BOOKINGS-002 | Add a booking | High | smoke |
| TC-BOOKINGS-003 | Empty form reports invalid fields | Medium | regression |
| TC-BOOKINGS-004 | A room must be selected | Medium | regression |
| TC-BOOKINGS-005 | Guest name length limits | Medium | regression |
| TC-BOOKINGS-006 | Check-out must follow check-in | High | regression |
| TC-BOOKINGS-007 | Past check-in is rejected | High | regression |
| TC-BOOKINGS-008 | Overlapping booking is rejected | High | regression |
| TC-BOOKINGS-009 | Back-to-back stays are allowed | High | regression |
| TC-BOOKINGS-010 | Filter by room and empty result | High | regression |
| TC-BOOKINGS-011 | Edit dialog is prefilled | High | smoke |
| TC-BOOKINGS-012 | Save changes to a booking | High | smoke |
| TC-BOOKINGS-013 | Cancel or Escape discards an edit | Medium | regression |
| TC-BOOKINGS-014 | An overlapping edit can be corrected | High | regression |
| TC-BOOKINGS-015 | Dismiss staff cancellation | Medium | regression |
| TC-BOOKINGS-016 | Confirm staff cancellation | High | smoke |
| TC-BOOKINGS-017 | Receptionist manages a booking | High | regression |
| TC-BOOKINGS-018 | Markup in a guest name stays text | Medium | regression |
| TC-BOOKINGS-019 | A name containing only spaces is rejected | Medium | regression |
| TC-BOOKINGS-020 | Failed Add request gives feedback | High | regression |
| TC-BOOKINGS-021 | Double-click sends only one Add request | Medium | regression |

---

## TC-BOOKINGS-001: Page controls and a booking row

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README |
| Automation | Partly automated: `tests/ui/bookings_page/test_bookings.py::test_added_booking_shows_in_the_table` checks row contents, not the whole page |

### Preconditions

- Room A has a booking for `M Guest`, D1 to D1+3.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open Bookings | Heading `Bookings`; empty Guest name, Check-in and Check-out; Room defaults to `Select a room`; `Add booking` is shown. |
| 2 | Inspect the filter and table | Filter defaults to `All rooms`. Columns are Guest, Room, Check-in, Check-out, Nights, Status and Actions. |
| 3 | Find `M Guest` | Its row shows room A's number, D1, D1+3, `3`, `Booked`, `Edit` and `Cancel booking`. |

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-BOOKINGS-002: Add a booking

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README; observed form reset |
| Automation | Partly automated: `tests/ui/bookings_page/test_bookings.py::test_added_booking_shows_in_the_table` checks the status and row |

### Preconditions

- Room A is free from D1 to D1+3.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Select room A and enter `M Guest`, D1 and D1+3; click `Add booking` | Status `Booking for M Guest added`; its row shows room A, the dates, `3` nights and `Booked`. |
| 2 | Inspect the form and reload the page | Room returns to `Select a room` and the other fields are empty. After reload the booking row remains. |

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-BOOKINGS-003: Empty form reports invalid fields

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README; observed validation text |
| Automation | Not automated |

### Preconditions

- The add form is empty.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click `Add booking` | An alert identifies Guest name, Check-in and Check-out as invalid; no booking is added. |
| 2 | Read the alert | Guest name says `String should have at least 2 characters`; each date says `Input should be a valid date or datetime, input is too short`. |

### Notes

- The empty-room issue is checked separately in TC-BOOKINGS-004.

---

## TC-BOOKINGS-004: A room must be selected

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README; observed error text |
| Automation | Not automated |

### Preconditions

- A room exists, but `Select a room` is selected in the add form.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter `M No Room`, D1 and D1+3; click `Add booking` | Alert `room not found`; the typed values remain and no `M No Room` row is added. |

### Notes

- The message does not tell the user to select a room; see Suspected defects.

---

## TC-BOOKINGS-005: Guest name length limits

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Technique | Boundary values |
| Automation | Not automated |

### Preconditions

- Room A exists. Each attempt uses a separate free one-night date.

### Test data

| Guest name length | Expected |
|---|---|
| 1 | Alert `Guest name: String should have at least 2 characters` |
| 2 | Booking added |
| 60 | Booking added |
| 61 | Alert `Guest name: String should have at most 60 characters` |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | For each value, select room A, enter the name and its free dates, then click `Add booking` | The result matches the table. Rejected values remain in the form; successful ones appear in their own rows. |

### Postconditions / cleanup

- Delete the successful bookings and room.

---

## TC-BOOKINGS-006: Check-out must follow check-in

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README; observed validation text |
| Automation | Not automated |

### Preconditions

- Room A exists.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter room A, `M Dates`, D1 as check-in and D1 as check-out; submit | Alert `Body: Value error, checkout must be after checkin`; the values remain and no row is added. |
| 2 | Change check-out to D1-1 and submit again | The same alert is shown; no row is added. |
| 3 | Change check-out to D1+1 and submit | Alert clears, `Booking for M Dates added` appears and the row shows `1` night. |

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-BOOKINGS-007: Past check-in is rejected

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Not automated |

### Preconditions

- Room A exists; choose dates both before the server's today, with check-out after check-in.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter room A, `M Past` and the past dates; click `Add booking` | Alert `checkin must not be in the past`; entered values remain and no `M Past` row appears. |

### Postconditions / cleanup

- Delete the room.

---

## TC-BOOKINGS-008: Overlapping booking is rejected

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Partly automated: `tests/ui/bookings_page/test_bookings.py::test_overlapping_booking_is_rejected` checks the error and rows, not the retained fields |

### Preconditions

- Room A has `M Existing` from D1 to D1+3.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Try adding `M Overlap` in room A from D1+1 to D1+4 | Alert `room is already booked for these dates`. Input remains, `M Existing` remains and `M Overlap` is not added. |

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-BOOKINGS-009: Back-to-back stays are allowed

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Not automated |

### Preconditions

- Room A has `M First` from D1 to D1+3.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Add `M Second` in room A from D1+3 to D1+4 | Status `Booking for M Second added`; both bookings appear, and the second row shows `1` night. |

### Postconditions / cleanup

- Delete both bookings and the room.

---

## TC-BOOKINGS-010: Filter by room and empty result

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Partly automated: `test_room_filter_shows_only_the_bookings_of_that_room` and `test_changing_the_room_filter_shows_the_other_rooms_bookings` in `tests/ui/bookings_page/test_bookings.py` |

### Preconditions

- Rooms A and B exist. A has `M First`; B has `M Second`. A third unique room has no bookings.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Select room A in `Filter by room` | `M First` is shown; `M Second` is not. |
| 2 | Select room B | `M Second` is shown; `M First` is not. |
| 3 | Select the room with no bookings | The table shows `No bookings yet`. |
| 4 | Select `All rooms` | Both test bookings are shown again. Other people's rows may also be present. |

### Postconditions / cleanup

- Delete the test bookings and all three rooms.

---

## TC-BOOKINGS-011: Edit dialog is prefilled

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README |
| Automation | Not automated |

### Preconditions

- Room A has `M Guest` from D1 to D1+3.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click `Edit` on the `M Guest` row | Dialog `Edit booking` opens with room A, `M Guest`, D1 and D1+3 filled in, plus `Save` and `Cancel`. |
| 2 | Click `Cancel` | The dialog closes and the row is unchanged. |

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-BOOKINGS-012: Save changes to a booking

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README |
| Automation | Partly automated: `tests/ui/bookings_page/test_bookings.py::test_edited_booking_is_saved` changes the guest name only |

### Preconditions

- Room A has `M Original` from D1 to D1+3; room B is free from D1+4 to D1+7.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Edit `M Original`: select room B, enter `M Edited`, D1+4 and D1+7; save | Dialog closes; status `Booking for M Edited updated`; row shows `M Edited`, room B, new dates, `3` nights and `Booked`. |
| 2 | Reload | The edited row remains and `M Original` is absent. |

### Postconditions / cleanup

- Delete the booking and both rooms.

---

## TC-BOOKINGS-013: Cancel or Escape discards an edit

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Automation | Automated: `tests/ui/bookings_page/test_bookings.py::test_discarded_booking_edit_is_not_saved` |

### Preconditions

- Room A has a booking for `M Original`.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Edit `M Original`, change the guest to `M Discarded`, then click `Cancel` | Dialog closes; `M Original` remains and `M Discarded` does not appear. |
| 2 | Open the edit again, change the guest and press Escape | Dialog closes; the original row remains unchanged. |

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-BOOKINGS-014: An overlapping edit can be corrected

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Not automated |

### Preconditions

- Room A has `M First` from D1 to D1+3 and `M Second` from D1+3 to D1+4.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Edit `M First` and change check-out to D1+4; save | Dialog stays open with `room is already booked for these dates`; the attempted value remains and the rows are unchanged. |
| 2 | Restore check-out to D1+3, change guest to `M Edited`, and save | Dialog closes, status `Booking for M Edited updated`; the row has the original dates and the new guest. |

### Postconditions / cleanup

- Delete both bookings and the room.

---

## TC-BOOKINGS-015: Dismiss staff cancellation

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Automation | Partly automated: `tests/ui/bookings_page/test_bookings.py::test_dismissing_cancel_keeps_the_booking` checks the row and messages |

### Preconditions

- Room A has a booked stay for `M Guest`.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click `Cancel booking` on the row | Confirmation asks `Cancel booking for M Guest?` |
| 2 | Dismiss the confirmation | The row remains booked; no success or error message appears. |

### Notes

- The result after dismissal was not separately recorded in this exploration; it is
  specified by the README and checked by the referenced automated test.

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-BOOKINGS-016: Confirm staff cancellation

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README |
| Automation | Automated: `tests/ui/bookings_page/test_bookings.py::test_cancelled_booking_leaves_the_table` |

### Preconditions

- Room A has a booked stay for `M Guest`.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click `Cancel booking` on the row and accept | Status `Booking for M Guest cancelled`; its row disappears. |

### Postconditions / cleanup

- Delete the room.

---

## TC-BOOKINGS-017: Receptionist manages a booking

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README; observed staff controls |
| Automation | Not automated |

### Preconditions

- Create an active receptionist and room A; sign in as that receptionist. Room A is free for a one-night stay from D1.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open Bookings, add `M Reception` in room A from D1 to D1+1 | Status `Booking for M Reception added`; a booked row appears. |
| 2 | Edit its guest to `M Reception Edited` and save | Status `Booking for M Reception Edited updated`; the edited row appears. |
| 3 | Cancel that booking and accept the confirmation | Status `Booking for M Reception Edited cancelled`; its row disappears. |

### Postconditions / cleanup

- As admin, delete the test receptionist and room.

---

## TC-BOOKINGS-018: Markup in a guest name stays text

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Judgment; observed |
| Automation | Not automated |

### Preconditions

- Room A is free for a one-night stay from D1.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Add guest `M <b>x</b>` for room A, D1 to D1+1 | The row shows the literal text `M <b>x</b>`; it is not rendered as bold markup. |

### Postconditions / cleanup

- Delete the booking and room.

---

## TC-BOOKINGS-019: A name containing only spaces is rejected

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Judgment |
| Automation | Not automated |

### Preconditions

- Room A is free for a one-night stay from D1.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter two spaces as the guest name, room A and D1 to D1+1; submit | An error asks for a meaningful guest name; no booking is created. |

### Notes

- The app accepted this input during exploration; see Suspected defects. README specifies a 2–60
  character length but does not explicitly prohibit whitespace-only names.

### Postconditions / cleanup

- If a booking was created, delete only the blank-looking row matching this room and dates; delete the room.

---

## TC-BOOKINGS-020: Failed Add request gives feedback

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | Judgment |
| Automation | Automated: `test_failed_add_booking_shows_an_error` (`tests/ui/bookings_page/test_bookings.py`), strict xfail while the app shows no message |

### Preconditions

- Room A is free for a one-night stay from D1. Use browser developer tools to block the
  booking submission request.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter room A, `M Network`, D1 and D1+1; click `Add booking` | An error tells the user the request failed; input remains for retry and no success is shown. |

### Notes

- The request was blocked during exploration; no alert or success appeared.

### Postconditions / cleanup

- Stop blocking requests; delete the room and any booking created by a later retry.

---

## TC-BOOKINGS-021: Double-click sends only one Add request

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Judgment |
| Automation | Automated: `test_double_click_on_add_booking_sends_one_request` (`tests/ui/bookings_page/test_bookings.py`), strict xfail while the button stays enabled |

### Preconditions

- Room A is free for a one-night stay from D1. Use developer tools or a test proxy to hold
  the booking submission requests, without forwarding them to the app.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter room A, `M Double`, D1 and D1+1; double-click `Add booking` while the request is held | Only one submission is sent and the button prevents another submission until it completes. |

### Notes

- Two requests were observed while held and the button remained enabled. Both requests were
  aborted; no duplicate real booking was demonstrated.

### Postconditions / cleanup

- Abort held requests, remove the interception and delete the room.

---

## Suspected defects

### Selecting no room gives an unhelpful error

- **Severity:** Low
- **Steps to reproduce:** Submit valid guest and dates with `Select a room` selected.
- **Expected:** A message asking the user to select a room (judgment).
- **Actual:** `room not found`.
- **Evidence:** Observed alert after submitting.
- **Related case:** TC-BOOKINGS-004.

### A whitespace-only guest is accepted

- **Severity:** Medium
- **Steps to reproduce:** Add a booking with two spaces as the guest name.
- **Expected:** Reject a name that appears blank (judgment).
- **Actual:** Booking is added with an apparently empty guest cell.
- **Evidence:** Observed success status and blank-looking table cell.
- **Related case:** TC-BOOKINGS-019.

### A failed Add request is silent

- **Severity:** Medium
- **Steps to reproduce:** Block the booking submission and submit valid values.
- **Expected:** Explain the failure and allow a retry (judgment).
- **Actual:** No alert or success message; the inputs remain.
- **Evidence:** Blocked request and empty alert/status during exploration.
- **Related case:** TC-BOOKINGS-020.

### A double-click sends two Add requests

- **Severity:** Medium
- **Steps to reproduce:** Hold Add requests and double-click the button.
- **Expected:** One request (judgment).
- **Actual:** Two requests were sent and the button remained enabled.
- **Evidence:** Two intercepted requests; both aborted before reaching the app.
- **Related case:** TC-BOOKINGS-021.

## Not covered / open questions

- Keyboard navigation and focus, screen-reader announcements, narrow layout and dark-theme
  readability were not checked in this exploration.
- Large lists, two-tab stale edits, lost sessions during an action, retry after a network failure,
  and the edit form's other validation boundaries were not checked here.
- Guest cancellation and deletion of guest-cancelled rows are covered in
  [booking-cancel-TC.md](booking-cancel-TC.md). Signed-out access is covered by
  [login-TC.md](login-TC.md); the redirect was also observed here.
- WebKit and real mobile devices were not explored. Cases are documented scenarios, not a claim
  that every case passed.
