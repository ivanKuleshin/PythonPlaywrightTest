# Home page: manual test cases

Derived from black-box exploration of the running app through the UI (2026-12-25).

Environment: app commit `f1a425d`, Chrome 159, viewport 1280x720, light color scheme.

## What the feature does (observed)

- The public page `/` shows the heading "Hotel Demo", a welcome text and the "Find a room" form:
  Check-in, Check-out, Room type, Guests and "Search".
- Check-in is today and Check-out tomorrow (local time), Room type "Any type", Guests 2.
- One search runs when the page opens. Later searches run only on "Search" or Enter.
- A room is listed when it is free for the dates, matches the type and holds at least that many guests.
  Cards are sorted by price, then number.
- A free room also has to fit its Available from / to dates; see [rooms](rooms-TC.md) TC-ROOMS-031 and 033.
- While a search runs, the status reads "Searching…" and "Search" is disabled.
- An error replaces the status and the list with a red message. The form keeps its values.
- "Details" opens the room page. "Book" opens it at the booking form with the searched dates filled in.
- The form is not stored: reload and "Back to search" return the defaults. The address bar never changes,
  and query parameters on `/` are ignored.

## Reference values

| Item             | Value |
|------------------|-------|
| Welcome text     | `Welcome to Hotel Demo. Pick your dates and find a room for your stay.` |
| Room types       | Any type, Single, Double, Twin, Family, Suite |
| Count message    | `<n> rooms available`, `1 room available` |
| No result        | `No rooms available for these dates` |
| Date order error | `checkout must be after checkin` |
| Past date error  | `checkin must not be in the past` |
| Request failure  | `Network error` |

## Common preconditions

- The app runs at `http://127.0.0.1:8765`.
- Signed out, no saved storage, on `/`, unless the case says otherwise.
- Rooms are created by the case itself. Other rooms may exist, so check only your own rooms.
  "D1", "D2" and so on in the steps mean future dates that the case picks.

## Index

| ID          | Title                                              | Priority | Suite      |
|-------------|----------------------------------------------------|----------|------------|
| TC-HOME-001 | Page opens with default search values and results  | High     | smoke      |
| TC-HOME-002 | Room card shows the room's data                    | High     | smoke      |
| TC-HOME-003 | Room type filter                                   | High     | regression |
| TC-HOME-004 | Guests filter                                      | High     | regression |
| TC-HOME-005 | Booked dates hide a room, back-to-back dates do not | High    | regression |
| TC-HOME-006 | Cards are sorted by price, then number             | Medium   | regression |
| TC-HOME-007 | No matching rooms                                  | Medium   | regression |
| TC-HOME-008 | Check-out not after Check-in is rejected           | High     | regression |
| TC-HOME-009 | Empty date is rejected                             | Medium   | regression |
| TC-HOME-010 | Guests outside 1-6 is blocked                      | Medium   | regression |
| TC-HOME-011 | Empty Guests searches without a guest filter       | Low      | regression |
| TC-HOME-012 | Loading state and no duplicate search              | Medium   | regression |
| TC-HOME-013 | Failed search shows an error and can be retried    | Medium   | regression |
| TC-HOME-014 | "Details" opens the room page                      | High     | smoke      |
| TC-HOME-015 | "Book" carries the searched dates                  | High     | smoke      |
| TC-HOME-016 | Search shows the current room list                 | Low      | regression |
| TC-HOME-017 | Reload and "Back to search" restore the defaults   | Low      | regression |
| TC-HOME-018 | Keyboard use                                       | Medium   | regression |
| TC-HOME-019 | Default dates follow the local date                | Medium   | regression |
| TC-HOME-020 | Narrow screen                                      | Low      | regression |
| TC-HOME-021 | Dark color scheme is readable                      | Low      | regression |
| TC-HOME-022 | Browser Back keeps form and results consistent     | Medium   | regression |
| TC-HOME-023 | Past Check-in is rejected                          | High     | regression |

Header for signed-in and signed-out visitors: see TC-LOGIN-015 in [`login-TC.md`](login-TC.md).

---

## TC-HOME-001: Page opens with default search values and results

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | smoke |
| Source     | README |
| Automation | Not automated |

### Preconditions

- One room exists with no bookings, max guests 2.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Open `/` | Heading "Hotel Demo", the welcome text, links Home (current), About, Contact, Sign-in, button "Theme: Auto" |
| 2 | Look at the form | Check-in is today, Check-out is tomorrow, Room type "Any type", Guests 2, button "Search" enabled |
| 3 | Look below the form | Without pressing anything, a count message is shown and the room's card is listed |

---

## TC-HOME-002: Room card shows the room's data

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | smoke |
| Source     | README |
| Automation | Not automated |

### Preconditions

- Room A: Suite, price 50, max guests 4, accessible, all five amenities.
- Room B: Family, price 10000, max guests 6, not accessible, no amenities.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Open `/` and find room A | "Room <number>", "Suite", "$50 / night", "Up to 4 guests", list Wi-Fi, TV, Balcony, Minibar, Sea view, badge "Accessible", links "Details" and "Book" |
| 2 | Find room B | "Family", "$10000 / night", "Up to 6 guests", no amenity list, no badge, both links |

---

## TC-HOME-003: Room type filter

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | regression |
| Source     | README |
| Technique  | Equivalence partitioning |
| Automation | Not automated |

### Preconditions

- One Suite room and one Family room exist, both max guests 2 or more, no bookings.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Choose Room type "Suite", press "Search" | The Suite room is listed, the Family room is not |
| 2 | Choose "Family", press "Search" | The Family room is listed, the Suite room is not |
| 3 | Choose "Any type", press "Search" | Both are listed |

---

## TC-HOME-004: Guests filter

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | regression |
| Source     | README |
| Technique  | Boundary value analysis |
| Automation | Not automated |

### Preconditions

- Rooms with max guests 1, 4 and 6 exist, no bookings.

### Test data

| Guests | Listed (of the three) |
|--------|-----------------------|
| 1      | 1, 4, 6 |
| 2      | 4, 6 |
| 6      | 6 |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | For each row, enter Guests and press "Search" | Exactly the listed rooms of the three are shown |

---

## TC-HOME-005: Booked dates hide a room, back-to-back dates do not

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | regression |
| Source     | README |
| Technique  | Boundary value analysis |
| Automation | Not automated |

### Preconditions

- A room exists with one booking from D1 to D1+2.

### Test data

| Check-in | Check-out | Room listed |
|----------|-----------|-------------|
| D1+1     | D1+3      | No  |
| D1+2     | D1+3      | Yes |
| D1-1     | D1        | Yes |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | For each row, enter the dates and press "Search" | The room is listed or missing as in the table |

---

## TC-HOME-006: Cards are sorted by price, then number

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README |
| Automation | Not automated |

### Preconditions

- Three rooms exist: `…-B` price 1, `…-C` price 2, `…-A` price 2.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Open `/` and compare the order of the three cards | `…-B`, then `…-A`, then `…-C` |

### Notes

- Observed with different prices (1, 50, 100, 10000). The equal-price order by number was seen only on other rooms priced 100.

---

## TC-HOME-007: No matching rooms

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README |
| Automation | Not automated |

### Preconditions

- No room of some type is free for D1 to D1+1 (for example, every Suite room is booked, or none exists).
  Because the app is shared, automation may need to fake an empty search answer.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Search D1 to D1+1 with that type | "No rooms available for these dates", no cards, no error |

---

## TC-HOME-008: Check-out not after Check-in is rejected

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | regression |
| Source     | README (rule); Observed (text) |
| Technique  | Boundary value analysis |
| Automation | Not automated |

### Test data

| Case     | Check-in | Check-out |
|----------|----------|-----------|
| Same day | D1       | D1   |
| Reversed | D1+2     | D1   |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Enter the dates, press "Search" | Error "checkout must be after checkin"; no count message, no cards; the entered values stay |
| 2 | Set Check-out to one day after Check-in, press "Search" | The error is gone; a count or no-result message is shown |

---

## TC-HOME-009: Empty date is rejected

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | Observed |
| Automation | Not automated |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Clear Check-in, press "Search" | An error is shown; no cards. Today's text is in Suspected defects |
| 2 | Fill Check-in, clear Check-out, press "Search" | Same |

---

## TC-HOME-010: Guests outside 1-6 is blocked

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README (range); Observed (browser validation) |
| Technique  | Boundary value analysis |
| Automation | Not automated |

### Test data

| Guests | Browser message (Chrome) |
|--------|--------------------------|
| 0      | Value must be greater than or equal to 1. |
| 7      | Value must be less than or equal to 6. |
| 1.5    | Please enter a valid value. The two nearest valid values are 1 and 2. |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Enter the value, press "Search" | The Guests field is focused and reports the message; no search runs; the earlier results stay |

---

## TC-HOME-011: Empty Guests searches without a guest filter

| Field      | Value |
|------------|-------|
| Priority   | Low |
| Suite      | regression |
| Source     | Observed |
| Automation | Not automated |

### Preconditions

- A room with max guests 1 exists.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Clear Guests, press "Search" | No error; the room with max guests 1 is listed |

---

## TC-HOME-012: Loading state and no duplicate search

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README |
| Automation | Automated: `test_repeated_submit_shows_loading_and_sends_one_search` and `test_answered_search_shows_the_rooms_again` (`tests/ui/home_page/test_home.py`) |

### Preconditions

- The search answer is slow (about 1.5 s): DevTools throttling, or `HOTEL_LATENCY_MS` on a separate app.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Double click "Search" | "Searching…" is shown, "Search" is disabled, the old cards are gone; one search request is sent |
| 2 | Wait for the answer | The count message and cards appear; "Search" is enabled |
| 3 | Press Enter three times quickly in Guests | One search request is sent |

---

## TC-HOME-013: Failed search shows an error and can be retried

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README (error area); Observed (text) |
| Automation | Automated: `test_failed_search_shows_a_network_error_and_keeps_the_values`, `test_search_works_again_after_a_failed_search` and `test_failed_search_on_page_load_shows_a_network_error` (`tests/ui/home_page/test_home.py`) |

### Preconditions

- One room exists. The search request can be blocked (DevTools request blocking, or a faked answer).

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Block the search request, press "Search" | "Network error"; no cards, no count message; "Search" is enabled; values stay |
| 2 | Unblock, press "Search" | The error is gone; the count message and the room are shown |
| 3 | Block again and reload the page | "Network error" on load, with the default form |

### Notes

- A status 500 answer with a plain text body also shows "Network error".

---

## TC-HOME-014: "Details" opens the room page

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | smoke |
| Source     | README |
| Automation | Not automated |

### Preconditions

- A room exists with a description and amenities.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Press "Details" on the room's card | `/rooms/<number>` opens with the same type, price, max guests, accessibility, description and amenities |
| 2 | Press "Back to search" | `/` opens with the default form and results |

---

## TC-HOME-015: "Book" carries the searched dates

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | smoke |
| Source     | README |
| Automation | Not automated |

### Preconditions

- A room exists with no bookings.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Search D1 to D1+2 | The room is listed |
| 2 | Press "Book" on its card | `/rooms/<number>?checkin=<D1>&checkout=<D1+2>#book` opens; Check-in and Check-out are prefilled; Guest name is empty |
| 3 | Go back to `/`, search D1 to D1+2, change Check-in without pressing "Search", press "Book" | The booking form has the searched dates, not the changed one |

### Notes

- Step 3 was checked on the link address, which keeps the searched dates until the next search.

---

## TC-HOME-016: Search shows the current room list

| Field      | Value |
|------------|-------|
| Priority   | Low |
| Suite      | regression |
| Source     | Observed |
| Technique  | State transition |
| Automation | Not automated |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Open `/`, then create a room elsewhere (API or another tab) | The list does not change by itself |
| 2 | Press "Search" | The new room is listed |
| 3 | Delete the room elsewhere, then press "Details" on its old card | Heading "Room not found" |

---

## TC-HOME-017: Reload and "Back to search" restore the defaults

| Field      | Value |
|------------|-------|
| Priority   | Low |
| Suite      | regression |
| Source     | Observed |
| Automation | Not automated |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Search with Suite, Guests 3 and future dates, then reload | Default form values and default search results |
| 2 | Open `/?checkin=2027-05-01&checkout=2027-05-02&type=Suite&guests=4` | Default form values; the parameters are ignored |

---

## TC-HOME-018: Keyboard use

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | Observed |
| Automation | Not automated |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Press Tab repeatedly from the page start | Home, About, Contact, Sign-in, theme button, Check-in (its parts and calendar button), Check-out (same), Room type, Guests, "Search", then each card's "Details" and "Book"; focus is visible (on the calendar buttons: not verified) |
| 2 | Focus "Search", press Space | One search runs |
| 3 | Press Enter in Guests | One search runs |

### Notes

- The number of Tab stops inside a date field depends on the browser. Observed in Chrome only.

---

## TC-HOME-019: Default dates follow the local date

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | README |
| Technique  | Boundary value analysis |
| Automation | Not automated |

### Test data

| Local time / zone                          | Check-in   | Check-out  |
|--------------------------------------------|------------|------------|
| 2027-12-31 23:30                           | 2027-12-31 | 2028-01-01 |
| Zone where the date is ahead of UTC (Pacific/Kiritimati)   | local today | local tomorrow |
| Zone where the date may be behind UTC (Pacific/Pago_Pago)  | local today | local tomorrow |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Set the browser clock or time zone as in the row and open `/` | The dates match the row |

---

## TC-HOME-020: Narrow screen

| Field      | Value |
|------------|-------|
| Priority   | Low |
| Suite      | regression |
| Source     | Observed |
| Automation | Manual only (layout needs human eyes) |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Set the width to 375 px and open `/` | The navigation wraps, cards are in one column, nothing overlaps |
| 2 | Check 375 px and 320 px | No horizontal scroll |

---

## TC-HOME-021: Dark color scheme is readable

| Field      | Value |
|------------|-------|
| Priority   | Low |
| Suite      | regression |
| Source     | README (Auto theme); Observed |
| Automation | Manual only (readability needs human eyes) |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Set the device scheme to dark and open `/` | Dark page; form, count message and cards are readable |
| 2 | Tab to "Search" | A focus ring is visible |
| 3 | Search with Check-out before Check-in | The red error is readable |

---

## TC-HOME-022: Browser Back keeps form and results consistent

| Field      | Value |
|------------|-------|
| Priority   | Medium |
| Suite      | regression |
| Source     | Judgment. **Known defect (xfail)**, see Suspected defects |
| Automation | Planned, as a strict `xfail` until the defect is fixed |

### Preconditions

- A Suite room exists with a booking from D1 to D1+2, and no other Suite room is free then.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Search D1 to D1+2, type "Suite" | "No rooms available for these dates" |
| 2 | Press "About", then browser Back | Form and results match: either the searched values with no rooms, or the defaults with default results |

---

## TC-HOME-023: Past Check-in is rejected

| Field      | Value |
|------------|-------|
| Priority   | High |
| Suite      | regression |
| Source     | README |
| Technique  | Boundary value analysis |
| Automation | Not automated |

### Preconditions

- A room exists with no bookings. The browser is in the same time zone as the app.

### Test data

| Check-in  | Check-out | Result |
|-----------|-----------|--------|
| Yesterday | Tomorrow  | Error "checkin must not be in the past"; no cards, no count message |
| Today     | Tomorrow  | The room is listed |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | For each row, enter the dates and press "Search" | As in the table |
| 2 | Open `/rooms/<number>?checkin=<yesterday>&checkout=<tomorrow>#book`, enter a guest name, press "Book now" | Error "checkin must not be in the past"; no confirmation page |

---

## Suspected defects

### After browser Back, the form and the results do not match

- **Severity:** Medium
- **Steps to reproduce:** 1. Search with non-default values (2027-03-11 to 2027-03-13, Suite) that find nothing. 2. Press "About". 3. Press browser Back.
- **Expected:** The results belong to the values in the form (judgment).
- **Actual:** The form shows the searched values, but the results are a new search with the defaults: "12 rooms available", including rooms of other types.
- **Evidence:** `.playwright-mcp/home-back.png`; the only request after Back was `checkin=2026-12-25&checkout=2026-12-26&guests=2`. Chrome only.
- **Related case:** TC-HOME-022

### Empty date shows a technical message

- **Severity:** Low
- **Steps to reproduce:** 1. Clear Check-in. 2. Press "Search".
- **Expected:** A message that names the field, for example "Check-in is required" (judgment).
- **Actual:** "Input should be a valid date or datetime, input is too short". The same for Check-out, so the user cannot tell which date is wrong.
- **Evidence:** observed in the page's error area.
- **Related case:** TC-HOME-009

### "Up to 1 guests"

- **Severity:** Low
- **Steps to reproduce:** 1. Create a room with max guests 1. 2. Open `/`.
- **Expected:** "Up to 1 guest" (judgment; the README wording is "Up to <n> guests", and it uses the singular for "1 room available").
- **Actual:** "Up to 1 guests".
- **Related case:** none

## Not covered / open questions

- TC-HOME-019: a zone behind the app's zone can now get "checkin must not be in the past" on load; only the field values are checked there.
- WebKit and real mobile devices: not checked.
- The booking form and confirmation page: only the dates handover from Home is covered.
- Theme switching on Home: the switcher is covered in [`theme-TC.md`](theme-TC.md) for other pages; only Auto with a dark device was checked here.
- Very large room lists: no paging seen with 13 rooms; more were not tried.
- Screen reader announcements of the status and error messages: not verified.
- A signed-out visit logs one console error (401 on `/api/auth/me`). This is the header's sign-in check.
