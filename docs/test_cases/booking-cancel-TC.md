# Guest booking cancellation: manual test cases

Derived from black-box exploration of the running app through the UI (2026-12-25).

Environment: app commit `1655755` plus the uncommitted cancellation changes, Chromium (headless),
viewport 1280x720, light color scheme.

## What the feature does (observed)

- The confirmation page `/booking/{reference}` has a "Cancel booking" button until 2 days before
  check-in. No sign-in is needed: whoever has the link can cancel.
- After cancelling, the page says "Booking cancelled" and the room is free for those dates.
- Staff see the booking as "Cancelled" and can only delete it. Their own "Cancel booking" button still
  deletes a booking.
- A staff delete always removes the booking, even if the guest cancelled it while the staff table was
  open. The guest's link then shows "Booking not found" (expected, confirmed by the user).

## Reference values

| Item | Value |
|---|---|
| Confirm dialog | `Cancel booking {reference}?` |
| Success status | `Your booking was cancelled` |
| Too late | `Free cancellation has ended.` and a `Contact us` link |

## Common preconditions

- The app runs at `http://127.0.0.1:8765`.
- Test data: a room with a unique number (for example `M-X1`), price 50. Each booking has its own dates.

## Index

| ID | Title | Priority | Suite |
|---|---|---|---|
| TC-CANCEL-001 | Guest cancels a booking | High | smoke |
| TC-CANCEL-002 | Dismissing the confirm keeps the booking | Medium | regression |
| TC-CANCEL-003 | Cancellation ends 2 days before check-in | High | regression |
| TC-CANCEL-004 | Cancelled dates can be booked again | High | regression |
| TC-CANCEL-005 | Staff see a cancelled booking and can delete it | Medium | regression |
| TC-CANCEL-006 | Cancelling in a second tab | Low | regression |
| TC-CANCEL-007 | Cancel works from the keyboard | Medium | regression |
| TC-CANCEL-008 | The button is disabled while cancelling | Low | regression |
| TC-CANCEL-009 | A failed cancellation can be retried | Medium | regression |
| TC-CANCEL-010 | Copy reference works after cancelling | Low | regression |
| TC-CANCEL-011 | Saving an edit of a just-cancelled booking is refused | Medium | regression |
| TC-CANCEL-012 | A room with only cancelled bookings can be deleted | Medium | regression |
| TC-CANCEL-013 | Staff can book the freed dates | Medium | regression |
| TC-CANCEL-014 | Guest page works on a narrow screen and in dark mode | Low | regression |

---

## TC-CANCEL-001: Guest cancels a booking

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | Requirement; README |
| Technique | State transition |
| Automation | Automated, steps 1-4 (`tests/ui/bookings_page/test_booking_flow.py::test_guest_cancels_a_booking`) |

### Preconditions

- A booking with check-in 10 days from today. Not signed in.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/booking/{reference}` | Heading "Booking confirmed", the booking details, buttons "Copy reference" and "Cancel booking". |
| 2 | Click "Cancel booking" | A confirm dialog "Cancel booking {reference}?". |
| 3 | Accept | Heading "Booking cancelled", status "Your booking was cancelled", the details stay, no "Cancel booking" button. |
| 4 | Reload | Heading "Booking cancelled", same details, no button, no status. |
| 5 | Click "Book another room", then browser Back | Heading "Booking cancelled", no button. |

### Postconditions / cleanup

- Delete the booking and room created.

---

## TC-CANCEL-002: Dismissing the confirm keeps the booking

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Automation | Automated (`tests/ui/bookings_page/test_booking_flow.py::test_dismissing_the_confirm_keeps_the_guest_booking`) |

### Preconditions

- A booking with check-in 10 days from today. Not signed in.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open the booking page, click "Cancel booking", dismiss the dialog | Nothing changes: same heading and button, no message. |
| 2 | Reload | Heading "Booking confirmed", the button is still there. |

### Postconditions / cleanup

- Delete the booking and room created.

---

## TC-CANCEL-003: Cancellation ends 2 days before check-in

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | Requirement; README |
| Technique | Boundary value analysis |
| Automation | Partly automated: +2 and +1 (`tests/ui/bookings_page/test_booking_flow.py::test_cancellation_ends_two_days_before_checkin`) |

### Preconditions

- A booking with the check-in from the table (dates by the server's clock). Not signed in.

### Test data

| Check-in | Expected |
|---|---|
| today | No button; "Free cancellation has ended." with a "Contact us" link |
| today + 1 | The same as today |
| today + 2 | "Cancel booking" is shown, no such text |
| today + 3 | The same as today + 2 |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open the booking page | The result from the table. |

### Postconditions / cleanup

- Delete the booking and room created.

---

## TC-CANCEL-004: Cancelled dates can be booked again

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | Requirement; README |
| Automation | Partly automated: step 2 (`tests/ui/bookings_page/test_booking_flow.py::test_cancelled_dates_can_be_booked_again`) |

### Preconditions

- A room whose only booking is cancelled. Not signed in.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | On Home, search for the cancelled dates | The room is listed. |
| 2 | Book that room for the same dates | "Booking confirmed" with the new guest. |

### Postconditions / cleanup

- Delete both bookings and the room.

---

## TC-CANCEL-005: Staff see a cancelled booking and can delete it

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Requirement; README |
| Automation | Partly automated: admin (`tests/ui/bookings_page/test_bookings.py::test_guest_cancelled_booking_can_only_be_deleted`) |

### Preconditions

- A booking cancelled by its guest. Signed in with the role from the table.

### Test data

| Role |
|---|
| admin |
| receptionist |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/admin/bookings` | The booking's row shows Status "Cancelled" and only a "Delete" button. |
| 2 | Click "Delete", dismiss the dialog | The dialog said "Delete booking for {guest}?"; the row stays. |
| 3 | Click "Delete", accept | Status "Booking for {guest} deleted", the row is gone. |

### Postconditions / cleanup

- Delete the room (and the receptionist user, if created).

### Notes

- Dismiss was checked as admin only.

---

## TC-CANCEL-006: Cancelling in a second tab

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | README |
| Automation | Not automated |

### Preconditions

- A booking with check-in 10 days from today, its page open in two tabs.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Cancel it in the first tab | Heading "Booking cancelled". |
| 2 | In the second tab click "Cancel booking" and accept | Error "booking is already cancelled", heading "Booking cancelled", no button. |

### Postconditions / cleanup

- Delete the booking and room created.

---

## TC-CANCEL-007: Cancel works from the keyboard

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Judgment (accessibility); Observed |
| Automation | Not automated |

### Preconditions

- A booking with check-in 10 days from today. Not signed in.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open the booking page, press Tab repeatedly | Order: Home, About, Contact, Sign-in, theme button, "Copy reference", "Cancel booking", "Book another room". |
| 2 | Focus "Cancel booking", press Enter | The confirm dialog opens. |
| 3 | Dismiss it | Focus stays on "Cancel booking". |
| 4 | Press Space and accept the dialog | Heading "Booking cancelled". |

### Postconditions / cleanup

- Delete the booking and room created.

---

## TC-CANCEL-008: The button is disabled while cancelling

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | Observed |
| Automation | Automated: `test_cancel_button_is_disabled_while_cancelling` and `test_answered_cancellation_shows_booking_cancelled` (`tests/ui/bookings_page/test_booking_flow.py`) |

### Preconditions

- A booking with check-in 10 days from today. Not signed in.
- The cancel request is slow (DevTools network throttling).

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click "Cancel booking" and accept | Until the answer arrives the button is disabled. |
| 2 | Wait for the answer | Heading "Booking cancelled", one cancel request in the Network tab. |

### Postconditions / cleanup

- Delete the booking and room created.

---

## TC-CANCEL-009: A failed cancellation can be retried

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README (errors); Observed (text) |
| Technique | Error guessing |
| Automation | Automated: `test_failed_cancellation_shows_an_error` and `test_failed_cancellation_can_be_retried` (`tests/ui/bookings_page/test_booking_flow.py`), blocked and 500 |

### Preconditions

- A booking with check-in 10 days from today. Not signed in.

### Test data

| Failure |
|---|
| The request is blocked (no network) |
| The server answers 500 |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Block or fail the cancel request (see the table), click "Cancel booking", accept | Error "Could not cancel the booking", heading "Booking confirmed", the button is enabled. |
| 2 | Remove the block, click "Cancel booking", accept | Heading "Booking cancelled", the error is gone. |

### Postconditions / cleanup

- Delete the booking and room created.

### Notes

- Retry (step 2) was checked after the blocked request only.

---

## TC-CANCEL-010: Copy reference works after cancelling

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | Observed |
| Automation | Not automated |

### Preconditions

- A cancelled booking. Not signed in.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open the booking page, click "Copy reference" | Status "Copied!", heading stays "Booking cancelled". |

### Postconditions / cleanup

- Delete the booking and room created.

---

## TC-CANCEL-011: Saving an edit of a just-cancelled booking is refused

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Automation | Not automated |

### Preconditions

- A booking with check-in 10 days from today. Signed in as the admin on `/admin/bookings`.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click "Edit" in the booking's row | The edit dialog opens. |
| 2 | Cancel the booking as its guest (another browser) | The guest page says "Booking cancelled". |
| 3 | Change the guest name in the dialog, click "Save" | Error "booking is cancelled" in the dialog. |
| 4 | Click "Cancel" in the dialog, reload the page | The row has the old name, Status "Cancelled" and only "Delete". |

### Postconditions / cleanup

- Delete the booking and room created.

### Notes

- Before the reload the row still shows "Booked".

---

## TC-CANCEL-012: A room with only cancelled bookings can be deleted

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Automation | Not automated |

### Preconditions

- A room with one booking with check-in 10 days from today. Signed in as the admin.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | On Rooms, click "Delete" for the room and accept | Error "room has bookings", the room stays. |
| 2 | Cancel the booking as its guest, then delete the room again | Status "Room {number} deleted". |
| 3 | Open the booking's link | "Booking not found". |

### Postconditions / cleanup

- None.

---

## TC-CANCEL-013: Staff can book the freed dates

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Requirement; README |
| Automation | Not automated |

### Preconditions

- A room whose only booking is cancelled. Signed in as the admin.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | On Bookings, add a booking of that room for the same dates | Status "Booking for {guest} added"; the new row is "Booked", the old one stays "Cancelled". |

### Postconditions / cleanup

- Delete both bookings and the room.

---

## TC-CANCEL-014: Guest page works on a narrow screen and in dark mode

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | Judgment; Observed |
| Automation | Manual only (layout, readability) |

### Preconditions

- One booking that can be cancelled and one that is too late.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open both pages at 375 and 320 px wide | No horizontal scroll, nothing overlaps. |
| 2 | Open the first page with the device in dark mode | Text, buttons and links are readable. |

### Postconditions / cleanup

- Delete the booking and room created.

---

## Suspected defects

### A deleted booking still shows its details and button

- **Severity:** Low
- **Steps to reproduce:** 1. Open a booking page. 2. Delete the booking as staff. 3. Click "Cancel
  booking" and accept.
- **Expected:** only "Booking not found", as after a reload (judgment).
- **Actual:** heading "Booking not found" and error "booking not found", but the details and the
  "Cancel booking" button stay.
- **Evidence:** `.playwright-mcp/c-deleted.png`, cancel request answers 404.
- **Related case:** none.

### Focus is lost after cancelling

- **Severity:** Low
- **Steps to reproduce:** 1. Cancel a booking with the keyboard.
- **Expected:** focus moves to the heading or the result message (judgment).
- **Actual:** the button disappears and focus goes back to the start of the page.
- **Evidence:** the focused element is the page body.
- **Related case:** TC-CANCEL-007.

### Staff bookings table does not fit a narrow screen

- **Severity:** Low
- **Steps to reproduce:** 1. Open `/admin/bookings` with a booking at 375 px wide.
- **Expected:** no horizontal scroll of the page (judgment).
- **Actual:** the page is 613 px wide. Not checked whether this happened before the Status column.
- **Evidence:** `.playwright-mcp/c-staff-375.png`.
- **Related case:** none.

## Not covered / open questions

- WebKit was not explored by hand (the automated tests ran on it).
- The exact moment the deadline changes (server midnight) and visitors in other time zones.
- "Filter by room" with several rooms: only checked that a cancelled booking stays listed for its room.
