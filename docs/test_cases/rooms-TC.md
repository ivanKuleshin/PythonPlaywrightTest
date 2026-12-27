# Rooms page: manual test cases

Derived from black-box exploration of the running app through the UI (2026-12-10).

Environment: app commit `c180734`, Chromium (Playwright MCP), viewport 1280x720 (375x700 for the narrow check), light and dark color scheme.

Scope: the staff page `/admin/rooms` (add, list, edit, delete rooms; date filter; availability dates; read-only view for a receptionist). The theme button is covered in [`theme-TC.md`](theme-TC.md) and sign-in in [`login-TC.md`](login-TC.md).

## What the feature does (observed)

- `/admin/rooms` (tab title `Hotel app - Rooms`, `<h1>Rooms</h1>`) has an "Add room" form above a table of rooms.
- Form: Number, Type (Single, Double, Twin, Family, Suite; default Double), Price, Accessible, Description, Max guests (default 2), Amenities (Wi-Fi, TV, Balcony, Minibar, Sea view), Available from, Available to (empty by default) and the "Add room" button.
- Available from / to limit the stays a room takes: check-in on or after "from", check-out on or before "to". An empty side has no limit. The public search, the date filter and booking creation follow them.
- The "Filter by date" form above the table (Check-in, Check-out, "Filter", "Show all") keeps the rooms the public search calls free for those dates. It stays on until "Show all" or a reload.
- Table columns: Number, Type, Price (`$250`), Accessible (Yes/No), Max guests, Amenities (comma-separated in a fixed order, `—` when none), Actions (Edit, Delete). Rows keep creation order, also after reload.
- A successful add shows `Room <number> added` and clears the form. Number is kept as typed, but numbers are unique ignoring letter case: `m-101` is rejected when `M-101` exists (TC-ROOMS-025).
- An error shows in a `role="alert"` above the table and the form keeps what was typed. The next successful action clears the alert.
- Edit opens a modal dialog prefilled with the room. Focus goes to Number. Save shows `Room <number> updated`. Errors show inside the dialog and the dialog stays open. The dialog is named `Edit room`. Cancel and Escape close it without saving.
- Delete asks a browser confirm `Delete room <number>?`. Accepting removes the room and shows `Room <number> deleted`; dismissing does nothing (TC-ROOMS-017, 027).
- A receptionist sees only the date filter and the table: the form is hidden, there is no Actions column and the Users link is hidden.
- Signed out, the page redirects to `/login?next=/admin/rooms`.
- With no rooms the table shows one row `No rooms yet`, for admin and receptionist (TC-ROOMS-026).

## Reference values

| Item                    | Value                                                              |
|-------------------------|--------------------------------------------------------------------|
| Admin credentials       | `admin` / `hotel-demo`                                             |
| Number empty and price empty | `Number: String should have at least 1 character; Price: Input should be greater than 0` |
| Price empty, 0 or negative | `Price: Input should be greater than 0`                       |
| Price above 10000       | `Price: Input should be less than or equal to 10000`               |
| Number longer than 10   | `Number: String should have at most 10 characters`                 |
| Number with a space or other character | `Number: String should match pattern '^[A-Za-z0-9-]+$'` |
| Max guests below 1      | `Max guests: Input should be greater than or equal to 1`           |
| Max guests above 6      | `Max guests: Input should be less than or equal to 6`              |
| Description over 500    | `Description: String should have at most 500 characters`           |
| Duplicate number        | `room <number> already exists`                                     |
| Delete room with bookings | `room has bookings`                                              |
| Room already deleted    | `room not found`                                                   |
| Empty table             | `No rooms yet`                                                     |
| Delete confirm          | `Delete room <number>?`                                            |
| "Available to" not after "Available from" | `Available to: Value error, must be after Available from` |
| Booking outside the dates | `room is not available for these dates`                          |
| Filter leaves no room   | `No rooms available for these dates`                               |

Validation messages read `<Field>: <server message>`; several problems are joined with `; ` in form order. The server part is the framework's own wording and may change; the field prefix is the rule.

## Common preconditions

- The app runs at `http://127.0.0.1:8765`. Use this host, not `localhost`.
- Signed in as admin on `/admin/rooms`, unless the case says otherwise.
- Room numbers in the cases start with `M-` and are unique per case, so cases can run in parallel and be cleaned up. Check only the rooms a case created, never the number of rows.

## Status legend

- **Retired** cases are kept in the index so the ID is never reused.
- **Partial** automation covers some, but not all, of a case's expected behavior.

## Index

| ID            | Title                                                        | Priority | Suite      | Automated |
|---------------|--------------------------------------------------------------|----------|------------|-----------|
| TC-ROOMS-001  | Add a room with all fields                                   | High     | smoke      | Yes |
| TC-ROOMS-002  | Add a room with only required fields uses defaults           | Medium   | regression | Yes |
| TC-ROOMS-003  | Add rooms at the limits of every field                       | Medium   | regression | Yes |
| TC-ROOMS-004  | Invalid values are rejected and the input is kept            | High     | regression | Yes |
| TC-ROOMS-005  | Empty form shows an error                                    | Medium   | regression | Yes |
| TC-ROOMS-006  | Duplicate room number is rejected                            | High     | regression | Yes |
| TC-ROOMS-007  | Description with markup and special characters stays text    | Medium   | regression | Yes |
| TC-ROOMS-008  | Rooms and amenities persist after reload                     | Medium   | regression | Yes |
| TC-ROOMS-009  | Enter key in the form submits it                             | Low      | regression | No |
| TC-ROOMS-010  | Double click on "Add room" creates one room                  | Medium   | regression | Yes |
| TC-ROOMS-011  | Edit dialog opens prefilled                                  | High     | smoke      | Yes |
| TC-ROOMS-012  | Saving an edit updates the row                               | High     | smoke      | Yes |
| TC-ROOMS-013  | Cancel discards the edit                                     | Medium   | regression | Yes |
| TC-ROOMS-014  | Escape discards the edit                                     | Medium   | regression | Yes |
| TC-ROOMS-015  | Invalid edit shows an error in the dialog and can be fixed   | Medium   | regression | Yes |
| TC-ROOMS-016  | Renaming a room to an existing number is rejected            | Medium   | regression | Yes |
| TC-ROOMS-017  | Delete a room                                                | High     | smoke      | Yes |
| TC-ROOMS-018  | A room with a booking cannot be deleted                      | High     | regression | Yes |
| TC-ROOMS-019  | Deleting a room already deleted in another tab               | -        | Retired    | - |
| TC-ROOMS-020  | Receptionist sees the rooms read-only                        | High     | regression | Yes |
| TC-ROOMS-021  | Signed-out visit redirects to sign-in                        | High     | smoke      | Yes |
| TC-ROOMS-022  | Keyboard: Tab order and Edit dialog                          | Medium   | regression | Yes |
| TC-ROOMS-023  | Narrow viewport (375 px)                                     | -        | Retired    | - |
| TC-ROOMS-024  | Dark color scheme is readable                                | Low      | regression | No |
| TC-ROOMS-025  | Room number is unique regardless of letter case        | High     | regression | Yes |
| TC-ROOMS-026  | Empty state when there are no rooms                    | Medium   | regression | Yes |
| TC-ROOMS-027  | Dismissing the delete confirmation keeps the room      | Medium   | regression | Yes |
| TC-ROOMS-028  | Room lookup by number ignores letter case              | Medium   | regression | Yes |
| TC-ROOMS-029  | Availability dates are saved with the room                   | High     | smoke      | Yes |
| TC-ROOMS-030  | Wrong availability dates are rejected                        | Medium   | regression | Yes |
| TC-ROOMS-031  | Search and filter respect the availability dates             | High     | regression | Yes |
| TC-ROOMS-032  | Clearing the dates removes the limit                         | Medium   | regression | Yes |
| TC-ROOMS-033  | Booking outside the availability dates is rejected           | High     | regression | Yes |
| TC-ROOMS-034  | Date filter hides booked rooms                               | High     | smoke      | Yes |
| TC-ROOMS-035  | Bad filter dates show an error                               | Medium   | regression | Yes |
| TC-ROOMS-036  | Date filter stays on, works for a receptionist, has an empty state | Medium   | regression | Yes |
| TC-ROOMS-037  | Focus and order of actions with the date filter              | Medium   | regression | Yes |

---

## TC-ROOMS-001: Add a room with all fields

| Field      | Value                                            |
|------------|--------------------------------------------------|
| Priority   | High                                             |
| Suite      | smoke                                            |
| Source     | README (Rooms page) and Observed                 |
| Technique  | CRUD                                             |
| Automation | Automated by `test_add_room_and_reset_form` (`tests/ui/rooms_page/test_rooms.py`) |

### Preconditions

- Signed in as admin. No room `M-101` exists.

### Test data

- Number `M-101`, Type `Suite`, Price `250`, Accessible checked, Description `Manual test room`, Max guests `4`, amenities Wi-Fi and Sea view.

### Steps

| # | Action                                              | Expected result                                                                              |
|---|-----------------------------------------------------|----------------------------------------------------------------------------------------------|
| 1 | Fill the form with the test data                    | All values show as entered                                                                   |
| 2 | Click "Add room"                                    | Message `Room M-101 added`; no alert                                                         |
| 3 | Look at the table                                   | A row `M-101`, `Suite`, `$250`, `Yes`, `4`, `Wi-Fi, Sea view`, with Edit and Delete          |
| 4 | Look at the form                                    | Cleared: Number, Price and Description empty, Type `Double`, Max guests `2`, no box checked  |

### Postconditions / cleanup

- Delete room `M-101`.

---

## TC-ROOMS-002: Add a room with only required fields uses defaults

| Field      | Value                                            |
|------------|--------------------------------------------------|
| Priority   | Medium                                           |
| Suite      | regression                                       |
| Source     | README (Rooms page, Business rules) and Observed |
| Automation | Automated by `test_add_room_with_required_fields_uses_defaults` (`tests/ui/rooms_page/test_rooms_medium_add.py`) |

### Preconditions

- Signed in as admin. No room `M-102` exists.

### Steps

| # | Action                                           | Expected result                                                                  |
|---|--------------------------------------------------|----------------------------------------------------------------------------------|
| 1 | Enter Number `M-102` and Price `100`; leave the rest | Type shows `Double`, Max guests `2`                                           |
| 2 | Click "Add room"                                 | Message `Room M-102 added`                                                       |
| 3 | Look at the row of `M-102`                       | `M-102`, `Double`, `$100`, `No`, `2`, `—`                                         |

### Postconditions / cleanup

- Delete room `M-102`.

---

## TC-ROOMS-003: Add rooms at the limits of every field

| Field      | Value                                        |
|------------|----------------------------------------------|
| Priority   | Medium                                       |
| Suite      | regression                                   |
| Source     | README (Business rules) and Observed         |
| Technique  | Boundary value analysis                      |
| Automation | Automated by `test_add_room_at_field_limits` and `test_maximum_length_description_is_preserved` (`tests/ui/rooms_page/test_rooms_medium_add.py`) |

### Preconditions

- Signed in as admin. None of the numbers below exist.

### Test data

| Number       | Type   | Price | Max guests | Description          |
|--------------|--------|-------|------------|----------------------|
| `M-12345678` | Single | 1     | 1          | empty                |
| `M-MAX`      | Family | 10000 | 6          | 500 times the letter `x` |

### Steps

| # | Action                                      | Expected result                                                                  |
|---|---------------------------------------------|----------------------------------------------------------------------------------|
| 1 | For each data row, fill the form, click "Add room" | Message `Room <number> added`, no alert                                   |
| 2 | Look at the table                           | `M-12345678`, `Single`, `$1`, `No`, `1`, `—`; `M-MAX`, `Family`, `$10000`, `No`, `6`, `—` (no thousands separator) |

### Postconditions / cleanup

- Delete both rooms.

---

## TC-ROOMS-004: Invalid values are rejected and the input is kept

| Field      | Value                                        |
|------------|----------------------------------------------|
| Priority   | High                                         |
| Suite      | regression                                   |
| Source     | README (Business rules, error format `<Field>: <message>`) and Observed |
| Technique  | Equivalence partitioning, boundary values    |
| Automation | Automated, all rows (`tests/ui/rooms_page/test_rooms.py`, `test_invalid_room_is_rejected_and_input_is_kept`) |

### Preconditions

- Signed in as admin, freshly loaded page. None of the numbers below exist.

### Test data

| Number         | Price   | Max guests | Description    | Alert                                              |
|----------------|---------|------------|----------------|----------------------------------------------------|
| `M-201`        | 0       | 2          | empty          | `Price: Input should be greater than 0`              |
| `M-201`        | -5      | 2          | empty          | `Price: Input should be greater than 0`              |
| `M-201`        | 10001   | 2          | empty          | `Price: Input should be less than or equal to 10000` |
| `M-201`        | empty   | 2          | empty          | `Price: Input should be greater than 0`              |
| `M-1234567890` | 100     | 2          | empty          | `Number: String should have at most 10 characters`   |
| `M 201`        | 100     | 2          | empty          | `Number: String should match pattern '^[A-Za-z0-9-]+$'` |
| `   ` (spaces) | 100     | 2          | empty          | `Number: String should match pattern '^[A-Za-z0-9-]+$'` |
| ` M-201 `      | 100     | 2          | empty          | `Number: String should match pattern '^[A-Za-z0-9-]+$'` |
| `M-201`        | 100     | 0          | empty          | `Max guests: Input should be greater than or equal to 1` |
| `M-201`        | 100     | 7          | empty          | `Max guests: Input should be less than or equal to 6` |
| `M-201`        | 100     | 2          | 501 times `x`  | `Description: String should have at most 500 characters` |

### Steps

| # | Action                                           | Expected result                                                                                   |
|---|--------------------------------------------------|---------------------------------------------------------------------------------------------------|
| 1 | For each data row, reload, fill the form and click "Add room" | The alert shows the text from the table; no `Room ... added` message          |
| 2 | Look at the form                                 | Every value is still there as typed                                                               |
| 3 | Look at the table                                | No row for the rejected number                                                                    |

### Notes

- With several wrong fields the alert lists every problem, each with its field name, for example Number `M-1234567890`, Price `10001`, Max guests `7` gives `Number: String should have at most 10 characters; Price: Input should be less than or equal to 10000; Max guests: Input should be less than or equal to 6`.
- The part after the field name is the server's wording.

---

## TC-ROOMS-005: Empty form shows an error

| Field      | Value                    |
|------------|--------------------------|
| Priority   | Medium                   |
| Suite      | regression               |
| Source     | Observed                 |
| Automation | Automated by `test_empty_room_form_shows_validation_errors` (`tests/ui/rooms_page/test_rooms_medium_add.py`) |

### Preconditions

- Signed in as admin, freshly loaded page, form untouched.

### Steps

| # | Action                  | Expected result                                                                                   |
|---|-------------------------|---------------------------------------------------------------------------------------------------|
| 1 | Click "Add room"        | Alert `Number: String should have at least 1 character; Price: Input should be greater than 0`; no room is added |

### Notes

- The browser does not block the submit. Each wrong field is named; the wording after the name is the server's.

---

## TC-ROOMS-006: Duplicate room number is rejected

| Field      | Value                                |
|------------|--------------------------------------|
| Priority   | High                                 |
| Suite      | regression                           |
| Source     | README (Business rules: unique number) |
| Automation | Automated by `test_duplicate_room_number_is_rejected` (`tests/ui/rooms_page/test_rooms.py`) |

### Preconditions

- Signed in as admin. Room `M-301` exists.

### Steps

| # | Action                                                  | Expected result                                          |
|---|---------------------------------------------------------|----------------------------------------------------------|
| 1 | Enter Number `M-301`, Price `100`, click "Add room"     | Alert `room M-301 already exists`; no status message      |
| 2 | Look at the table and form                              | Still one `M-301` row; the form keeps `M-301` and `100`   |

### Postconditions / cleanup

- Delete room `M-301`.

### Notes

- Numbers differing only in letter case are covered by TC-ROOMS-025.

---

## TC-ROOMS-007: Description with markup and special characters stays text

| Field      | Value                                    |
|------------|------------------------------------------|
| Priority   | Medium                                   |
| Suite      | regression                               |
| Source     | Observed                                 |
| Technique  | Error guessing                           |
| Automation | Automated by `test_room_description_special_characters_are_preserved` (`tests/ui/rooms_page/test_rooms_medium_add.py`); Escape is covered by `test_discarding_edit_preserves_room_and_focus` (`tests/ui/rooms_page/test_rooms_medium_edit.py`) |

### Preconditions

- Signed in as admin. No room `M-HTML` exists.

### Test data

- Number `M-HTML`, Price `50`, Description `O'Brien <b>x</b> <img src=x onerror=alert(1)> 😀 Номер`.

### Steps

| # | Action                                        | Expected result                                                              |
|---|-----------------------------------------------|------------------------------------------------------------------------------|
| 1 | Add the room                                  | Message `Room M-HTML added`; no browser alert dialog appears                 |
| 2 | Click "Edit" in the row of `M-HTML`           | Description shows exactly the text entered, tags visible as text             |
| 3 | Press Escape                                  | The dialog closes                                                            |

### Postconditions / cleanup

- Delete room `M-HTML`.

---

## TC-ROOMS-008: Rooms and amenities persist after reload

| Field      | Value                                    |
|------------|------------------------------------------|
| Priority   | Medium                                   |
| Suite      | regression                               |
| Source     | README (amenities in a fixed order) and Observed |
| Automation | Automated by `test_added_room_and_amenities_survive_reload` (`tests/ui/rooms_page/test_rooms_medium_add.py`) |

### Preconditions

- Signed in as admin. No room `M-ALL` exists.

### Steps

| # | Action                                                                    | Expected result                                            |
|---|---------------------------------------------------------------------------|------------------------------------------------------------|
| 1 | Add `M-ALL`, Price `75`, with all five amenities checked                  | Message `Room M-ALL added`                                 |
| 2 | Look at the Amenities cell                                                | `Wi-Fi, TV, Balcony, Minibar, Sea view`                    |
| 3 | Reload the page                                                           | The `M-ALL` row is there with the same values              |

### Postconditions / cleanup

- Delete room `M-ALL`.

---

## TC-ROOMS-009: Enter key in the form submits it

| Field      | Value                    |
|------------|--------------------------|
| Priority   | Low                      |
| Suite      | regression               |
| Source     | Observed                 |
| Automation | Not automated            |

### Preconditions

- Signed in as admin. No room `M-KEY` exists.

### Steps

| # | Action                                                      | Expected result                         |
|---|-------------------------------------------------------------|-----------------------------------------|
| 1 | Enter Number `M-KEY`, Price `20`; press Enter in the Price field | Message `Room M-KEY added`; row appears |

### Postconditions / cleanup

- Delete room `M-KEY`.

---

## TC-ROOMS-010: Double click on "Add room" creates one room

| Field      | Value                                            |
|------------|--------------------------------------------------|
| Priority   | Medium                                           |
| Suite      | regression                                       |
| Source     | Judgment (a repeated action must not confuse the user) |
| Technique  | Error guessing                                   |
| Automation | Automated by `test_double_click_adds_one_room` (`tests/ui/rooms_page/test_rooms_medium_add.py`); holds the first request while checking the double-click |

### Preconditions

- Signed in as admin. No room `M-DBL` exists.

### Steps

| # | Action                                                  | Expected result                                                              |
|---|---------------------------------------------------------|------------------------------------------------------------------------------|
| 1 | Enter Number `M-DBL`, Price `10`; double-click "Add room" | Exactly one `M-DBL` row                                                    |
| 2 | Look at the messages                                    | Only `Room M-DBL added`; the alert is empty; "Add room" is enabled again |

### Postconditions / cleanup

- Delete room `M-DBL`.

---

## TC-ROOMS-011: Edit dialog opens prefilled

| Field      | Value                                    |
|------------|------------------------------------------|
| Priority   | High                                     |
| Suite      | smoke                                    |
| Source     | README (Rooms page) and Observed         |
| Automation | Automated by `test_edit_dialog_opens_prefilled` (`tests/ui/rooms_page/test_rooms.py`) |

### Preconditions

- Signed in as admin. Room `M-401` exists: Suite, `250`, Accessible, Description `Manual test room`, Max guests `4`, Wi-Fi and Sea view.

### Steps

| # | Action                                   | Expected result                                                                                                              |
|---|------------------------------------------|------------------------------------------------------------------------------------------------------------------------------|
| 1 | Click "Edit" in the row of `M-401`       | A modal dialog named `Edit room` (found by role `dialog` and that name) opens; focus is in Number                                                            |
| 2 | Look at the fields                       | Number `M-401`, Type `Suite`, Price `250`, Accessible checked, Description `Manual test room`, Max guests `4`, only Wi-Fi and Sea view checked |
| 3 | Look at the buttons                      | "Save" and "Cancel"                                                                                                          |

### Postconditions / cleanup

- Press Escape, delete room `M-401`.

---

## TC-ROOMS-012: Saving an edit updates the row

| Field      | Value                                    |
|------------|------------------------------------------|
| Priority   | High                                     |
| Suite      | smoke                                    |
| Source     | README (Rooms page) and Observed         |
| Technique  | CRUD                                     |
| Automation | Automated by `test_saved_edit_updates_the_row` (`tests/ui/rooms_page/test_rooms.py`); step 5 (reload) not automated |

### Preconditions

- Signed in as admin. Room `M-402` exists: Suite, `250`, Accessible, Max guests `4`, Wi-Fi and Sea view.

### Steps

| # | Action                                                                                     | Expected result                                                            |
|---|--------------------------------------------------------------------------------------------|----------------------------------------------------------------------------|
| 1 | Click "Edit" in the row of `M-402`. Set Type `Family`, Price `260`, uncheck Accessible, uncheck Wi-Fi, check TV | Fields show the new values                                  |
| 2 | Click "Save"                                                                               | The dialog closes; message `Room M-402 updated`                            |
| 3 | Look at the row                                                                            | `M-402`, `Family`, `$260`, `No`, `4`, `TV, Sea view`                       |
| 4 | Look at the focus                                                                          | Focus is on the Edit button of the `M-402` row                             |
| 5 | Reload the page                                                                            | The row keeps the new values                                               |

### Postconditions / cleanup

- Delete room `M-402`.

---

## TC-ROOMS-013: Cancel discards the edit

| Field      | Value                    |
|------------|--------------------------|
| Priority   | Medium                   |
| Suite      | regression               |
| Source     | README (Rooms page)      |
| Automation | Automated by `test_discarding_edit_preserves_room_and_focus` and `test_discarded_edit_is_not_saved` (cancel cases, `tests/ui/rooms_page/test_rooms_medium_edit.py`) |

### Preconditions

- Signed in as admin. Room `M-403` exists with Price `100`.

### Steps

| # | Action                                              | Expected result                                                              |
|---|-----------------------------------------------------|------------------------------------------------------------------------------|
| 1 | Click "Edit" in the row of `M-403`, set Price `999` |                                                                              |
| 2 | Click "Cancel"                                      | The dialog closes; no message; row still shows `$100`; focus is on the Edit button of that row |

### Postconditions / cleanup

- Delete room `M-403`.

---

## TC-ROOMS-014: Escape discards the edit

| Field      | Value                    |
|------------|--------------------------|
| Priority   | Medium                   |
| Suite      | regression               |
| Source     | README (Rooms page)      |
| Automation | Automated by `test_discarding_edit_preserves_room_and_focus` and `test_discarded_edit_is_not_saved` (escape cases, `tests/ui/rooms_page/test_rooms_medium_edit.py`) |

### Preconditions

- Signed in as admin. Room `M-404` exists with Price `250`.

### Steps

| # | Action                                              | Expected result                                                         |
|---|-----------------------------------------------------|-------------------------------------------------------------------------|
| 1 | Click "Edit" in the row of `M-404`, set Price `998` |                                                                         |
| 2 | Press Escape                                        | The dialog closes; no message; row still shows `$250`; focus is on the Edit button of that row |

### Postconditions / cleanup

- Delete room `M-404`.

---

## TC-ROOMS-015: Invalid edit shows an error in the dialog and can be fixed

| Field      | Value                                                   |
|------------|---------------------------------------------------------|
| Priority   | Medium                                                  |
| Suite      | regression                                              |
| Source     | README (errors inside the dialog, error format); texts Observed |
| Automation | Automated by `test_invalid_edit_keeps_dialog_input_and_original_row` and `test_invalid_edit_can_be_corrected_and_saved` (`tests/ui/rooms_page/test_rooms_medium_edit.py`) |

### Preconditions

- Signed in as admin. Room `M-405` exists with Price `250`.

### Steps

| # | Action                                      | Expected result                                                                     |
|---|---------------------------------------------|-------------------------------------------------------------------------------------|
| 1 | Click "Edit" in the row of `M-405`, set Price `0`, click "Save" | The dialog stays open; alert inside it `Price: Input should be greater than 0`; Price still `0`; row still `$250` |
| 2 | Set Price `260`, click "Save"               | The dialog closes; message `Room M-405 updated`; row shows `$260`                   |

### Postconditions / cleanup

- Delete room `M-405`.

---

## TC-ROOMS-016: Renaming a room to an existing number is rejected

| Field      | Value                    |
|------------|--------------------------|
| Priority   | Medium                   |
| Suite      | regression               |
| Source     | README (unique number) and Observed |
| Automation | Automated by `test_edit_to_existing_room_number_is_rejected` (`tests/ui/rooms_page/test_rooms_medium_edit.py`) |

### Preconditions

- Signed in as admin. Rooms `M-406` and `M-407` exist.

### Steps

| # | Action                                                            | Expected result                                                         |
|---|-------------------------------------------------------------------|-------------------------------------------------------------------------|
| 1 | Click "Edit" in the row of `M-406`, set Number `M-407`, click "Save" | The dialog stays open; alert `room M-407 already exists`; both rows unchanged |

### Postconditions / cleanup

- Press Escape, delete both rooms.

### Notes

- Renaming to a number that differs only in case (`m-407`) is rejected too (TC-ROOMS-025).

---

## TC-ROOMS-017: Delete a room

| Field      | Value                                    |
|------------|------------------------------------------|
| Priority   | High                                     |
| Suite      | smoke                                    |
| Source     | README (Rooms page, confirm dialog) and Observed |
| Technique  | CRUD                                     |
| Automation | Automated by `test_delete_room` (`tests/ui/rooms_page/test_rooms.py`); step 3 (reload) not automated |

### Preconditions

- Signed in as admin. Room `M-501` exists and has no bookings.

### Steps

| # | Action                                      | Expected result                                                                            |
|---|---------------------------------------------|--------------------------------------------------------------------------------------------|
| 1 | Click "Delete" in the row of `M-501`        | A browser confirm dialog with the text `Delete room M-501?` opens                          |
| 2 | Accept the dialog                           | Message `Room M-501 deleted`; the row is gone; focus is in the Number field of the add form |
| 3 | Reload the page                             | `M-501` is still not in the table                                                          |

### Notes

- Dismissing the dialog is TC-ROOMS-027.

---

## TC-ROOMS-018: A room with a booking cannot be deleted

| Field      | Value                                                  |
|------------|--------------------------------------------------------|
| Priority   | High                                                   |
| Suite      | regression                                             |
| Source     | README (DELETE 409 if the room has bookings); text Observed |
| Automation | Automated: step 1 by `test_room_with_booking_cannot_be_deleted`, step 2 by `test_room_can_be_deleted_after_its_booking_is_deleted` (`tests/ui/rooms_page/test_rooms.py`) |

### Preconditions

- Signed in as admin. Room `M-502` exists with one booking (guest `MTest Guest`, 2030-01-10 to 2030-01-12).

### Steps

| # | Action                                | Expected result                                            |
|---|---------------------------------------|------------------------------------------------------------|
| 1 | Click "Delete" in the row of `M-502`  | Alert `room has bookings`; the row stays                   |
| 2 | Delete the booking, then click "Delete" in the row of `M-502` again | Message `Room M-502 deleted`; the alert is cleared; the row is gone |

---

## TC-ROOMS-019: Retired

Retired on request: the stale row after "room not found" is out of scope. The ID is not reused.

---

## TC-ROOMS-020: Receptionist sees the rooms read-only

| Field      | Value                                                  |
|------------|--------------------------------------------------------|
| Priority   | High                                                   |
| Suite      | regression                                             |
| Source     | README (Rooms page, Roles and permissions)             |
| Technique  | Decision table                                         |
| Automation | Automated by `test_receptionist_sees_rooms_read_only` (`tests/ui/rooms_page/test_rooms.py`) |

### Preconditions

- A receptionist user exists (for example `m-recep`) and an admin-created room `M-601` exists. Signed in as the receptionist.

### Steps

| # | Action                                | Expected result                                                                                              |
|---|---------------------------------------|--------------------------------------------------------------------------------------------------------------|
| 1 | Open `/admin/rooms`                   | Header `Signed in as m-recep (Receptionist)`; links Home, Rooms and Bookings only (no Users)                       |
| 2 | Look at the page                      | No "Add room" form or button; the "Filter by date" form is shown; the table shows `M-601`; columns Number, Type, Price, Accessible, Max guests, Amenities, with no Actions column and no Edit or Delete buttons |

### Postconditions / cleanup

- Delete room `M-601` and the receptionist.

### Notes

- Checked at API level: a receptionist's `POST /api/rooms` answers 403, an anonymous one 401. `GET /api/rooms` is public (200).

---

## TC-ROOMS-021: Signed-out visit redirects to sign-in

| Field      | Value                                    |
|------------|------------------------------------------|
| Priority   | High                                     |
| Suite      | smoke                                    |
| Source     | README (Pages)                           |
| Automation | Automated by `test_signed_out_visitor_is_sent_to_login` (`tests/ui/login_page/test_login.py`) |

### Preconditions

- Not signed in (no `token` cookie).

### Steps

| # | Action                    | Expected result                                  |
|---|---------------------------|--------------------------------------------------|
| 1 | Open `/admin/rooms`       | The URL becomes `/login?next=/admin/rooms`; the Sign in page shows |

---

## TC-ROOMS-022: Keyboard: Tab order and Edit dialog

| Field      | Value                                    |
|------------|------------------------------------------|
| Priority   | Medium                                   |
| Suite      | regression                               |
| Source     | Observed                                 |
| Automation | Automated by `test_tab_moves_to_the_next_rooms_control`, `test_tab_moves_from_edit_to_delete`, `test_enter_opens_edit_dialog` (`tests/ui/rooms_page/test_rooms_keyboard.py`), `test_shift_tab_moves_from_add_to_available_to`, `test_tab_moves_from_add_to_the_date_filter` (`tests/ui/rooms_page/test_rooms_keyboard.py`), `test_tab_moves_from_show_all_to_first_room_action` (`tests/ui/rooms_page/test_rooms_empty.py`), and the escape case of `test_discarding_edit_preserves_room_and_focus` (`tests/ui/rooms_page/test_rooms_medium_edit.py`) |

### Preconditions

- Signed in as admin. Room `M-701` exists.

### Steps

| # | Action                                                                  | Expected result                                                                                                  |
|---|-------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|
| 1 | From the "Rooms" link press Tab repeatedly                              | Focus goes Bookings, Users, theme button, Log out, Number, Type, Price, Accessible, Description, Max guests, the five amenities, Available from, Available to (each date has month, day and year stops), "Add room", the filter's Check-in, Check-out, "Filter", "Show all", then Edit and Delete of each row |
| 2 | Focus the Edit button of `M-701` and press Enter                        | The dialog opens with focus in Number                                                                            |
| 3 | Press Escape                                                            | The dialog closes; focus is on the Edit button of `M-701`                                                         |

### Postconditions / cleanup

- Delete room `M-701`.

### Notes

- The focus ring is a thin 1 px outline (also visible in dark scheme on the Edit button). Whether the dialog traps Tab was not verified; the dialog is a native modal.

---

## TC-ROOMS-023: Retired

Retired on request: the narrow-viewport overflow is out of scope. The ID is not reused.

---

## TC-ROOMS-024: Dark color scheme is readable

| Field      | Value                                                   |
|------------|---------------------------------------------------------|
| Priority   | Low                                                     |
| Suite      | regression                                              |
| Source     | Judgment                                                |
| Automation | Manual only (readability needs human eyes)              |

### Preconditions

- Signed in as admin, browser color scheme set to dark, theme button on Auto. At least one room exists.

### Steps

| # | Action                  | Expected result                                                                                          |
|---|-------------------------|----------------------------------------------------------------------------------------------------------|
| 1 | Open `/admin/rooms`     | Dark background; labels, inputs, table, borders and buttons are readable (seen on the screenshot)         |

---

## TC-ROOMS-025: Room number is unique regardless of letter case

| Field      | Value                                                       |
|------------|-------------------------------------------------------------|
| Priority   | High                                                        |
| Suite      | regression                                                  |
| Source     | Requirement: numbers are compared ignoring letter case (user), also in README |
| Technique  | Equivalence partitioning                                    |
| Automation | Automated: step 1 by `test_room_number_is_unique_ignoring_letter_case_when_adding`, step 2 by `test_renaming_a_room_to_another_numbers_case_variant_is_rejected`, step 3 by `test_room_can_be_renamed_to_its_own_number_in_another_letter_case` (`tests/ui/rooms_page/test_rooms.py`) |

### Preconditions

- Signed in as admin. Room `M-801` exists. No room `m-801` exists.

### Steps

| # | Action                                                              | Expected result                                                                  |
|---|---------------------------------------------------------------------|----------------------------------------------------------------------------------|
| 1 | Enter Number `m-801`, Price `100`, click "Add room"                 | Alert `room m-801 already exists` (same text as for an exact duplicate); no row `m-801`; the form keeps its values |
| 2 | Add a room `M-802`. Click "Edit" in its row, set Number `m-801`, click "Save" | The dialog stays open with a duplicate alert; `M-802` is unchanged        |
| 3 | In the same dialog set Number `m-802`, click "Save"                 | Accepted (decided): a room does not clash with itself, so a case-only rename is allowed; message `Room m-802 updated`, the row shows `m-802` |

### Postconditions / cleanup

- Delete `M-801` and `M-802`.

### Notes

- Before the fix step 1 created a second room `m-801`.
- Decided: the table shows the number as typed. Uniqueness ignores case.

---

## TC-ROOMS-026: Empty state when there are no rooms

| Field      | Value                                                       |
|------------|-------------------------------------------------------------|
| Priority   | Medium                                                      |
| Suite      | regression                                                  |
| Source     | Requirement: show an empty state (user), also in README. Before the fix only the header row showed |
| Automation | Automated by the empty-table and add/delete tests in `tests/ui/rooms_page/test_rooms_empty.py`; marked `empty_state`. CI runs them in parallel using a room list isolated to each test's browser page. |

### Preconditions

- For a manual run, start a fresh Hotel app with no rooms and sign in as admin.

### Steps

| # | Action                  | Expected result                                                             |
|---|-------------------------|-----------------------------------------------------------------------------|
| 1 | Open `/admin/rooms`     | The table shows one row with the text `No rooms yet` |
| 2 | Add room `M-901`        | The empty-state row disappears; the row `M-901` shows                       |
| 3 | Delete room `M-901`     | The empty-state row shows again without a page reload |
| 4 | Sign in as a receptionist and open the page | The same empty-state text shows (the row spans the 6 columns a receptionist sees; 7 for an admin) |

### Notes

- The row is centered and in italics, like `No bookings yet` on the Bookings page.

---

## TC-ROOMS-027: Dismissing the delete confirmation keeps the room

| Field      | Value                                                   |
|------------|---------------------------------------------------------|
| Priority   | Medium                                                  |
| Suite      | regression                                              |
| Source     | README (Rooms page); same behaviour as Users and Bookings |
| Automation | Automated by `test_dismissing_delete_keeps_room` and `test_room_remains_after_dismissing_delete_and_reloading` (`tests/ui/rooms_page/test_rooms_medium_edit.py`) |

### Preconditions

- Signed in as admin. Room `M-502` exists and has no bookings.

### Steps

| # | Action                                           | Expected result                                                         |
|---|--------------------------------------------------|-------------------------------------------------------------------------|
| 1 | Click "Delete" in the row of `M-502`             | A browser confirm dialog `Delete room M-502?` opens                     |
| 2 | Dismiss it (Cancel)                              | The row `M-502` is still there; no `Room M-502 deleted` message; no alert |
| 3 | Reload the page                                  | `M-502` is still in the table                                           |

### Postconditions / cleanup

- Delete room `M-502` (accept the dialog).

### Notes

- A message that was already on the page before the click (for example `Room M-502 added`) stays: it is cleared only when the delete goes ahead.

---

## TC-ROOMS-028: Room lookup by number ignores letter case

| Field      | Value                                                   |
|------------|---------------------------------------------------------|
| Priority   | Medium                                                  |
| Suite      | regression                                              |
| Source     | README (Business rules, `by-number` API); requirement from the user |
| Automation | Automated by `test_public_room_page_accepts_number_in_another_case` (`tests/ui/rooms_page/test_room_lookup.py`) |

### Preconditions

- Room `M-803` exists. Signed-in state is not needed (public page and API).

### Steps

| # | Action                                              | Expected result                                       |
|---|-----------------------------------------------------|-------------------------------------------------------|
| 1 | Open `/rooms/m-803`                                 | The room page opens (HTTP 200) (verified by status only; the heading `Room M-803` was not looked at) |
| 2 | Request `GET /api/rooms/by-number/m-803`            | HTTP 200 with the room `M-803`                        |

### Postconditions / cleanup

- Delete room `M-803`.

---

## TC-ROOMS-029: Availability dates are saved with the room

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | smoke |
| Source     | README (Rooms page, Business rules) |
| Automation | Automated: `test_added_room_keeps_its_availability_dates` (`tests/ui/rooms_page/test_rooms_availability.py`) |

### Preconditions

- Signed in as admin. No room `M-901` exists.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Add room `M-901`, price 100, Available from 2030-06-10, Available to 2030-06-20 | `Room M-901 added` |
| 2 | Reload and click "Edit" in its row | Both dates are shown in the dialog |

### Postconditions / cleanup

- Delete room `M-901`.

---

## TC-ROOMS-030: Wrong availability dates are rejected

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README (Rooms page, Business rules) |
| Automation | Automated: cases `window-reversed` and `window-same-day` of `test_invalid_room_is_rejected_and_input_is_kept` (`tests/ui/rooms_page/test_rooms.py`) |

### Preconditions

- Signed in as admin.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Add a room with Available from 2030-06-20, Available to 2030-06-10 | Alert `Available to: Value error, must be after Available from`; input kept; no row |
| 2 | Set both dates to 2030-06-10 and add again | Same alert; no row |

### Postconditions / cleanup

- None.

---

## TC-ROOMS-031: Search and filter respect the availability dates

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | regression |
| Source     | README (Rooms page, Business rules) |
| Automation | Automated: `test_public_search_and_room_filter_respect_the_availability_dates` (`tests/ui/rooms_page/test_rooms_availability.py`) |

### Preconditions

- Signed in as admin. A room without dates and rooms with: both dates (06-10 to 06-20), only from 06-10, only to 06-20 (all 2030).

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Search on `/` and filter on `/admin/rooms` for 06-10 to 06-20 | The two-date room is listed (edges are included) |
| 2 | Repeat for 06-09 to 06-12 and 06-18 to 06-21 | The two-date room is not listed |
| 3 | Only-from room: 08-01 to 08-03, then 06-08 to 06-10 | Listed, then not listed |
| 4 | Only-to room: 04-01 to 04-03, then 06-20 to 06-22 | Listed, then not listed |
| 5 | Check the room without dates | Listed every time |

### Postconditions / cleanup

- Delete the rooms.

---

## TC-ROOMS-032: Clearing the dates removes the limit

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README (Rooms page, Business rules) |
| Automation | Automated: `test_clearing_the_dates_makes_the_room_always_available` (`tests/ui/rooms_page/test_rooms_availability.py`) |

### Preconditions

- Signed in as admin. Room `M-902` has dates 2030-06-10 to 2030-06-20.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Filter 2030-07-01 to 2030-07-03 | `M-902` is not listed |
| 2 | Click "Show all", edit `M-902`, empty both dates, save | `Room M-902 updated` |
| 3 | Filter the same dates again | `M-902` is listed |

### Postconditions / cleanup

- Delete room `M-902`.

---

## TC-ROOMS-033: Booking outside the availability dates is rejected

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | regression |
| Source     | README (Rooms page, Business rules) |
| Automation | Automated: `test_guest_cannot_book_outside_the_availability_dates`, `test_staff_cannot_add_a_booking_outside_the_availability_dates`, `test_booking_cannot_be_moved_outside_the_availability_dates`, `test_booking_cannot_be_moved_to_a_room_not_available_for_its_dates`, `test_booking_outside_narrowed_dates_can_still_be_renamed` (`tests/ui/rooms_page/test_rooms_availability.py`) |

### Preconditions

- Room `M-903` has dates 2030-06-10 to 2030-06-20.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Book 06-09 to 06-11 (2030) on `/rooms/M-903` | `room is not available for these dates` |
| 2 | Staff: "Add booking" for 06-19 to 06-21 | Same error; no row |
| 3 | Add a booking 06-10 to 06-12, then edit its check-in to 06-09 | Same error in the dialog |
| 4 | Edit only its check-out to 06-21; then move a booking dated outside the window into `M-903` | Same error both times |
| 5 | Change the room's Available from to 2031-01-01 | Saved; the booking stays |
| 6 | Edit only the guest name of that booking | Saved |

### Postconditions / cleanup

- Delete the bookings and room `M-903`.

---

## TC-ROOMS-034: Date filter hides booked rooms

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | smoke |
| Source     | README (Rooms page, Business rules) |
| Automation | Automated: `test_date_filter_hides_the_booked_room_and_show_all_brings_it_back`, `test_date_filter_follows_the_booked_nights`, `test_date_filter_counts_a_cancelled_booking_as_free` (`tests/ui/rooms_page/test_rooms_date_filter.py`) |

### Preconditions

- Signed in as admin. Room `M-904` is booked 2030-03-10 to 2030-03-13; room `M-905` has no booking.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Filter 2030-03-10 to 2030-03-13 | `M-905` listed, `M-904` not |
| 2 | Filter 03-08 to 03-10, then 03-13 to 03-15 | Both listed (back-to-back stays) |
| 3 | Filter dates that overlap the start, the end, the inside or all of the booking | `M-904` not listed |
| 4 | Click "Show all" | Both listed; the filter dates are empty |
| 5 | Cancel the booking as its guest and filter 03-10 to 03-13 | `M-904` is listed |

### Postconditions / cleanup

- Delete the booking and the rooms.

---

## TC-ROOMS-035: Bad filter dates show an error

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README (Rooms page, Business rules) |
| Automation | Automated: `test_bad_filter_dates_show_an_error_and_keep_the_table` (`tests/ui/rooms_page/test_rooms_date_filter.py`) |

### Preconditions

- Signed in as admin. The filter is applied for 2030-03-10 to 2030-03-13.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Set Check-out before Check-in, click "Filter" | `checkout must be after checkin`; the table does not change |
| 2 | Set Check-in to yesterday | `checkin must not be in the past`; the table does not change |
| 3 | Empty Check-in | `Check-in: Input should be a valid date or datetime, input is too short`; the table does not change |

### Postconditions / cleanup

- None.

---

## TC-ROOMS-036: Date filter stays on, works for a receptionist, has an empty state

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README (Rooms page, Business rules) |
| Automation | Automated: `test_date_filter_stays_on_after_adding_a_room`, `test_date_filter_stays_on_after_editing_a_room`, `test_date_filter_stays_on_after_deleting_a_room`, `test_receptionist_can_filter_rooms_by_date` (`tests/ui/rooms_page/test_rooms_date_filter.py`), `test_date_filter_with_no_free_room_shows_the_unavailable_row` (`tests/ui/rooms_page/test_rooms_empty.py`) |

### Preconditions

- A booked room exists and the filter is applied for its dates.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | As admin, add a room, then edit a free room, then delete one | The booked room stays hidden after each |
| 2 | As a receptionist, filter the same dates | The booked room is not listed |
| 3 | With only the booked room in the list, filter its dates | One row `No rooms available for these dates` |

### Postconditions / cleanup

- Delete the booking and the rooms.

---

## TC-ROOMS-037: Focus and order of actions with the date filter

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README (Rooms page) |
| Automation | Automated: `test_edit_that_removes_the_row_from_the_filter_moves_focus_to_number`, `test_date_filter_buttons_keep_focus_when_pressed_by_keyboard`, `test_slow_reload_does_not_bring_back_a_removed_filter` (`tests/ui/rooms_page/test_rooms_date_filter.py`) |

### Preconditions

- Signed in as admin. A booked room and a free room exist.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Set the booked dates, focus "Filter", press Enter; then do the same with "Show all" | The table updates; focus stays on the pressed button |
| 2 | Filter, edit the free room so that its Available from is after the filter dates, save | The row goes away; focus is in Number |
| 3 | Filter, slow down `GET /api/rooms`, add a room and click "Show all" before the table reloads | The table ends up unfiltered, with empty filter dates |

### Postconditions / cleanup

- Delete the booking and the rooms.

---

## Suspected defects

None open. Six defects found on 2026-12-10 were fixed in the app and re-checked in the browser the same day (the fix is not committed yet):

| Defect                                                     | Now                                                                  | Case                          |
|------------------------------------------------------------|----------------------------------------------------------------------|-------------------------------|
| Error messages without field names                         | `<Field>: <message>`, also on Bookings and Users                     | TC-ROOMS-004, 005, 015        |
| Double click on "Add room": success and error together     | One room, one message; the button is disabled while the request runs | TC-ROOMS-010                  |
| `M-101` and `m-101` both accepted                          | Rejected: `room m-101 already exists`                                | TC-ROOMS-025, 016             |
| Delete without confirmation                                | Confirm `Delete room <number>?`                                      | TC-ROOMS-017, 027             |
| Focus lost after Save and Delete; Edit dialog unnamed      | Focus on the row's Edit button / the Number field; dialog named `Edit room` | TC-ROOMS-011, 012, 017  |
| No empty state                                             | Row `No rooms yet`                                                   | TC-ROOMS-026                  |

## Not covered / open questions

- Out of scope on request: the stale row after "room not found" (old TC-ROOMS-019) and the table overflow at 375 px (old TC-ROOMS-023). Both still happen.
- Decimal values (`99.5` in Price, `2.5` in Max guests): the page showed no alert and added no room, which suggests the browser's own validation blocks them. The browser message itself was not checked (not verified).
- Whether Tab stays inside the Edit dialog (not verified).
- Price shows without a thousands separator (`$10000`); the Bookings page and the public pages were not compared.
- A 500-character description is not shown in the table, so table layout with long values was not tried.
- Slow server (`HOTEL_LATENCY_MS`), a lost session during an action (cookie cleared, then Add or Delete) and corrupted storage were not tried.
- The shared `<Field>: <message>` format was checked only on the Add forms of Bookings and Users (empty values), not on every error of those pages. The Home, Room and Contact pages keep their own message code and are unchanged.
