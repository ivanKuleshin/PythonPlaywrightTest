# Contact page: manual test cases

Derived from black-box exploration of the running app through the UI (2026-12-14).

Environment: app commit `77d524d`, Chromium (Playwright MCP), viewport 1280x800, light color scheme.

## What the feature does (observed)

- `/contact` is a public page (no sign-in needed). It shows an address block (fictional address, phone link `tel:+10000000000`, email link `mailto:info@hotel-demo.example`) and the form "Send a message".
- Fields: Name, Email, Topic (Choose a topic / Booking / Billing / Feedback / Other), Message, button "Send message".
- Validation runs in the browser when the button is pressed. Each invalid field gets an error under it. No request is sent while any error is shown.
- Errors are re-checked only on the next submit. Typing in a field does not remove its error. After a new submit, errors of fixed fields disappear.
- Valid data: `POST /api/contact` returns 201. The page shows "Thank you, <name>! We will reply within 24 hours." and the form is emptied. The text is shown as plain text (no HTML).
- Name, Email and Message are trimmed before validation and sending.
- The status message stays after the form is used again, until the next successful send. The form is not kept on reload.

## Reference values

| What | Value |
|------|-------|
| Name error (empty) | `Name is required` |
| Name error (too long) | `Name must be at most 60 characters` |
| Email error | `Enter a valid email address` |
| Topic error | `Choose a topic` |
| Message error (short) | `Message must be at least 10 characters` |
| Message error (long) | `Message must be at most 1000 characters` |
| Success message | `Thank you, <name>! We will reply within 24 hours.` |
| Name length | 2 to 60 characters (after trimming) |
| Message length | 10 to 1000 characters (after trimming) |

## Common preconditions

- App running at `http://127.0.0.1:8765`; the user is not signed in unless a case says otherwise.
- Clean browser state (no cookies, empty `localStorage`), light theme, window about 1280x800.
- Test data uses names that start with `M-` so that it can be found and deleted. Messages are deleted through `DELETE /api/contact/{id}` as admin.
- A valid set used in many cases ("valid data"): Name `M-Ann`, Email `m-ann@example.com`, Topic `Booking`, Message `Hello, this is a test message`.

## Index

| ID                | Title                                                         | Priority | Suite      |
|-------------------|---------------------------------------------------------------|----------|------------|
| TC-CONTACT-001    | Page shows contact details and the form                       | High     | smoke      |
| TC-CONTACT-002    | Send a valid message                                          | High     | smoke      |
| TC-CONTACT-003    | Empty form shows all four errors and sends nothing            | High     | smoke      |
| TC-CONTACT-004    | Name length limits                                            | Medium   | regression |
| TC-CONTACT-005    | Message length limits                                         | Medium   | regression |
| TC-CONTACT-006    | Invalid email addresses are rejected                          | Medium   | regression |
| TC-CONTACT-007    | Values are trimmed before sending                             | Medium   | regression |
| TC-CONTACT-008    | Topic must be chosen                                          | Medium   | regression |
| TC-CONTACT-009    | Fixing errors and resubmitting clears old errors              | Medium   | regression |
| TC-CONTACT-010    | Special characters are shown as plain text                    | Medium   | regression |
| TC-CONTACT-011    | Retired (keyboard/accessibility is out of scope)              | -        | -          |
| TC-CONTACT-012    | Contact link in the header and on About opens the page        | Low      | regression |
| TC-CONTACT-013    | Double click on "Send message" sends one message              | Medium   | regression |
| TC-CONTACT-014    | Retired (accessibility/contrast is out of scope)              | -        | -          |
| TC-CONTACT-015    | Signed-in staff can send a message                            | Medium   | regression |
| TC-CONTACT-016    | Phone and email links                                         | Low      | regression |

---

## TC-CONTACT-001: Page shows contact details and the form

| Field      | Value                                     |
|------------|-------------------------------------------|
| Priority   | High                                      |
| Suite      | smoke                                     |
| Source     | README (Contact page); observed labels    |
| Automation | Not automated                             |

### Preconditions

- Not signed in.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Open `/contact` | Heading "Contact us". In the main navigation the link "Contact" is the current page. |
| 2 | Look at the address block | Text "Hotel Demo, 1 Example Street, Sampletown", phone link "+1 000 000 0000" (`tel:+10000000000`), email link "info@hotel-demo.example" (`mailto:info@hotel-demo.example`). |
| 3 | Look at the form "Send a message" | Fields Name, Email, Topic, Message are empty; Topic shows "Choose a topic" with the options Booking, Billing, Feedback, Other. Button "Send message". No error and no status text. |

### Postconditions / cleanup

- None.

### Notes

- Opening the page signed out logs a 401 for `/api/auth/me` in the console. This is the header's sign-in check, not an error of the page.

---

## TC-CONTACT-002: Send a valid message

| Field      | Value                                     |
|------------|-------------------------------------------|
| Priority   | High                                      |
| Suite      | smoke                                     |
| Source     | README (Contact page)                     |
| Automation | Partly automated: steps 1 and 2 by `test_valid_message_is_sent_and_form_is_reset` (`tests/ui/contact_page/test_contact_form.py`); step 3 (stored message content) is not checked |

### Preconditions

- Not signed in.

### Test data

- Valid data (see Common preconditions).

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Open `/contact` and fill all four fields with valid data | No errors are shown. |
| 2 | Click "Send message" | Status text "Thank you, M-Ann! We will reply within 24 hours." Name, Email, Message are empty and Topic is back to "Choose a topic". No error text. |
| 3 | As admin, check the message list (`GET /api/contact`) | Contains a message with name `M-Ann`, email `m-ann@example.com`, topic `Booking`, message `Hello, this is a test message`. |

### Postconditions / cleanup

- Delete the created message (`DELETE /api/contact/{id}`).

---

## TC-CONTACT-003: Empty form shows all four errors and sends nothing

| Field      | Value                                     |
|------------|-------------------------------------------|
| Priority   | High                                      |
| Suite      | smoke                                     |
| Source     | README (Contact page)                     |
| Automation | Automated by `test_empty_form_shows_an_error_under_every_field_and_sends_nothing` (`tests/ui/contact_page/test_contact_form.py`) |

### Preconditions

- Not signed in; `/contact` open with an empty form.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Click "Send message" without typing anything | Under Name: "Name is required". Under Email: "Enter a valid email address". Under Topic: "Choose a topic". Under Message: "Message must be at least 10 characters". |
| 2 | Check the fields and the network | Each of the four fields shows its error. No request to `/api/contact` was sent. No status text. |

### Postconditions / cleanup

- None.

---

## TC-CONTACT-004: Name length limits

| Field      | Value                                                  |
|------------|--------------------------------------------------------|
| Priority   | Medium                                                 |
| Suite      | regression                                             |
| Source     | README (name 2-60); the "at most 60" text is Observed  |
| Technique  | Boundary values                                        |
| Automation | Partly automated: rows `A` and three spaces by `test_invalid_value_shows_only_its_own_error` cases `name-too-short`, `name-only-spaces` (`tests/ui/contact_page/test_contact_form.py`); the sent rows (2, 60 characters) and the 61-character row are not automated |

### Preconditions

- Not signed in; `/contact` open. All other fields hold valid data (Email `m-ann@example.com`, Topic `Other`, Message `0123456789`).

### Test data

| Name | Result |
|------|--------|
| `A` (1 char) | Error under Name, nothing sent |
| `Al` (2 chars) | Sent, status "Thank you, Al! ..." |
| 60 times `N` | Sent, status shows the full 60-character name |
| 61 times `N` | Error "Name must be at most 60 characters", nothing sent |
| three spaces | Error "Name is required", nothing sent |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | For each row of the data table: enter the name, click "Send message" | The result in the table. Sent messages must be deleted afterwards. |

### Postconditions / cleanup

- Delete the messages created by the rows that were sent (names `Al`, `NNN...`).

### Notes

- Name `A` (1 character) shows "Name is required", which is misleading: the field is not empty (see defects). The expected text of that row is therefore not fixed; check only that an error is shown and nothing is sent.

---

## TC-CONTACT-005: Message length limits

| Field      | Value                                                  |
|------------|--------------------------------------------------------|
| Priority   | Medium                                                 |
| Suite      | regression                                             |
| Source     | README (message 10-1000, trimmed); the "at most 1000" text is Observed |
| Technique  | Boundary values                                        |
| Automation | Partly automated: the 9-character row and a space-padded short message by cases `message-short`, `message-trimmed` of `test_invalid_value_shows_only_its_own_error` (`tests/ui/contact_page/test_contact_form.py`); the sent rows and the 1000/1001-character rows are not automated |

### Preconditions

- Not signed in; `/contact` open. Name `M-Bob`, Email `a@b.co`, Topic `Other`.

### Test data

| Message | Result |
|---------|--------|
| `123456789` (9 chars) | "Message must be at least 10 characters", nothing sent |
| `0123456789` (10 chars) | Sent, status "Thank you, M-Bob! ..." |
| 10 characters with 2 spaces on each side (`  12345678  `) | "Message must be at least 10 characters" (spaces do not count), nothing sent |
| 1000 times `m` | Sent |
| 1001 times `m` | "Message must be at most 1000 characters", nothing sent |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | For each row: enter the message, click "Send message" | The result in the table. |

### Postconditions / cleanup

- Delete the messages that were sent.

---

## TC-CONTACT-006: Invalid email addresses are rejected

| Field      | Value                                     |
|------------|-------------------------------------------|
| Priority   | Medium                                    |
| Suite      | regression                                |
| Source     | README (email `x@y.z`, no spaces)         |
| Technique  | Equivalence partitions                    |
| Automation | Partly automated: rows `a@b` and a missing `@` by cases `email-no-dot`, `email-no-at` of `test_invalid_value_shows_only_its_own_error` (`tests/ui/contact_page/test_contact_form.py`); the other rows are not automated |

### Preconditions

- Not signed in; `/contact` open. Name `M-Bob`, Topic `Other`, Message `0123456789`.

### Test data

| Email | Result |
|-------|--------|
| `abc` | "Enter a valid email address", nothing sent |
| `a@b` | "Enter a valid email address", nothing sent |
| `a b@c.de` | "Enter a valid email address", nothing sent |
| `a@@b.co` | "Enter a valid email address", nothing sent |
| `a@b.co` | Sent |

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | For each row: enter the email, click "Send message" | The result in the table. |

### Postconditions / cleanup

- Delete the message that was sent.

---

## TC-CONTACT-007: Values are trimmed before sending

| Field      | Value                                     |
|------------|-------------------------------------------|
| Priority   | Medium                                    |
| Suite      | regression                                |
| Source     | README ("Values are trimmed")             |
| Automation | Not automated                             |

### Preconditions

- Not signed in.

### Test data

- Name `  M-Bo  ` (two spaces on each side), Email `  a@b.co  `, Topic `Other`, Message `0123456789`.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Enter the test data and click "Send message" | Status "Thank you, M-Bo! We will reply within 24 hours." (no extra spaces). |
| 2 | As admin, check the stored message | Name is `M-Bo` and email is `a@b.co`. |

### Postconditions / cleanup

- Delete the created message.

---

## TC-CONTACT-008: Topic must be chosen

| Field      | Value                                     |
|------------|-------------------------------------------|
| Priority   | Medium                                    |
| Suite      | regression                                |
| Source     | README                                    |
| Automation | Partly automated: step 1 by case `topic-missing` of `test_invalid_value_shows_only_its_own_error` (`tests/ui/contact_page/test_contact_form.py`); step 2 (each topic is accepted) is not automated |

### Preconditions

- Not signed in; `/contact` open.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Fill Name, Email and Message with valid data; leave Topic on "Choose a topic". Click "Send message" | Only "Choose a topic" is shown under Topic; no other error. Nothing is sent. |
| 2 | Choose each of Booking, Billing, Feedback, Other in turn and send | Each is accepted (status "Thank you, ..."); the stored message has that topic. |

### Postconditions / cleanup

- Delete the messages created in step 2.

### Notes

- Step 2 was verified for Booking, Billing, Feedback and Other.

---

## TC-CONTACT-009: Fixing errors and resubmitting clears old errors

| Field      | Value                                     |
|------------|-------------------------------------------|
| Priority   | Medium                                    |
| Suite      | regression                                |
| Source     | README; behaviour of old errors is Observed |
| Automation | Not automated                             |

### Preconditions

- Not signed in; `/contact` open with an empty form.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Click "Send message" | Four errors are shown. |
| 2 | Fill all fields with valid data (do not click yet) | The four errors are still shown (they are not updated while typing). The typed values stay. |
| 3 | Click "Send message" | All errors disappear; the status "Thank you, M-Ann! ..." appears. |
| 4 | Click "Send message" on an empty form, then fill everything except Topic and click again | Only "Choose a topic" remains; the other three errors are gone and the typed values stay. |

### Postconditions / cleanup

- Delete the message created in step 3.

### Notes

- That errors stay while typing is only the current behaviour (see defects).

---

## TC-CONTACT-010: Special characters are shown as plain text

| Field      | Value                                     |
|------------|-------------------------------------------|
| Priority   | Medium                                    |
| Suite      | regression                                |
| Source     | Observed                                  |
| Automation | Not automated                             |

### Preconditions

- Not signed in.

### Test data

- Name `<b>X</b> O'Brien 😀 Иван`, Email `a@b.co`, Topic `Feedback`, Message `<script>alert(1)</script> line1` + new line + `line2`.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Enter the data and click "Send message" | Status reads exactly `Thank you, <b>X</b> O'Brien 😀 Иван! We will reply within 24 hours.` as text: no bold text, no script runs, no dialog. |
| 2 | As admin, check the stored message | Name and message are stored exactly as typed. |

### Postconditions / cleanup

- Delete the created message.

---

## TC-CONTACT-012: Contact link in the header and on About opens the page

| Field      | Value                                     |
|------------|-------------------------------------------|
| Priority   | Low                                       |
| Suite      | regression                                |
| Source     | README                                    |
| Automation | Partly automated: step 1 by `test_contact_us_link_opens_the_contact_page` (`tests/ui/about_page/test_about_faq.py`); step 2 (main navigation link) is not automated |

### Preconditions

- Not signed in.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Open `/about`, click "Contact us" | URL is `/contact`, heading "Contact us". |
| 2 | Open `/`, click "Contact" in the main navigation | Same page; the "Contact" link is marked as the current page. |

### Postconditions / cleanup

- None.

### Notes

- Both steps verified.

---

## TC-CONTACT-013: Double click on "Send message" sends one message

| Field      | Value                                     |
|------------|-------------------------------------------|
| Priority   | Medium                                    |
| Suite      | regression                                |
| Source     | Judgment (same rule as the Rooms page: the button is disabled while the request runs) |
| Automation | Automated: `test_double_click_on_send_message_sends_one_request` and `test_double_clicked_message_is_stored_once` (`tests/ui/contact_page/test_contact_form.py`) |

### Preconditions

- Not signed in; `/contact` open with valid data; the API answers slowly (for example `HOTEL_LATENCY_MS=800`), or the request is delayed.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Double-click "Send message" | The button is disabled while the request runs; exactly one `POST /api/contact` is sent. |
| 2 | As admin, list the messages | Exactly one message with the test name. |

### Postconditions / cleanup

- Delete the created message(s).

### Notes

- **Fixed and verified (2026-12-14):** the button is disabled while the request runs; a double click sent one `POST /api/contact`, one message was stored, and the button was enabled again after the status appeared. Before the fix, two requests were sent and two messages stored.

---

## TC-CONTACT-015: Signed-in staff can send a message

| Field      | Value                                                     |
|------------|-----------------------------------------------------------|
| Priority   | Medium                                                    |
| Suite      | regression                                                |
| Source     | README (Roles: "Contact: POST" is allowed for everyone)   |
| Technique  | Roles / permissions                                       |
| Automation | Not automated                                             |

### Preconditions

- One user per role exists: admin (`admin`) and a receptionist (for example `m-recep`).

### Test data

- Valid data with Name `M-Admin` (admin run) or `M-Recep` (receptionist run), Email `s@b.co`, Topic `Feedback`, Message `signed in message ok`.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Sign in as the admin, open `/contact` | The header shows Home, About, Contact, Rooms, the theme switcher and "Log out". The form is shown as for a guest. |
| 2 | Fill the form with the admin data and click "Send message" | Status "Thank you, M-Admin! We will reply within 24 hours."; no error; the form is empty. The request returns 201. |
| 3 | Log out, sign in as the receptionist, open `/contact` | Same header and form. |
| 4 | Fill the form with the receptionist data and click "Send message" | Status "Thank you, M-Recep! We will reply within 24 hours."; no error; the form is empty. The request returns 201. |
| 5 | As admin, check the message list | Both `M-Admin` and `M-Recep` messages exist. |

### Postconditions / cleanup

- Delete both messages and the receptionist user.

---

## TC-CONTACT-016: Phone and email links

| Field      | Value                                                     |
|------------|-----------------------------------------------------------|
| Priority   | Low                                                       |
| Suite      | regression                                                |
| Source     | Observed                                                  |
| Automation | Not automated                                             |

### Preconditions

- Not signed in; `/contact` open.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Click the phone link "+1 000 000 0000" | The link target is `tel:+10000000000`. The contact page stays open (same URL, no new tab). No JavaScript dialog (alert, confirm) appears. |
| 2 | Click the email link "info@hotel-demo.example" | The link target is `mailto:info@hotel-demo.example`. The contact page stays open (same URL, no new tab). No JavaScript dialog (alert, confirm) appears. |

### Postconditions / cleanup

- None.

### Notes

- Any "open in app" prompt is browser or system UI, not a JavaScript dialog; the automation browser shows none.

---

## Suspected defects

### Double click sends the message twice (FIXED, verified 2026-12-14)

- **Severity:** Medium
- **Steps to reproduce:**
  1. Slow the API down (delay `/api/contact` by about 800 ms).
  2. Fill the form with valid data (Name `M-Dbl2`).
  3. Double-click "Send message".
  4. As admin, list `/api/contact`.
- **Expected:** one message. The button is disabled while the request runs, as on the Rooms page (README, Rooms page).
- **Actual:** two `POST /api/contact` requests, two messages named `M-Dbl2`. The button stayed enabled during the request.
- **Evidence:** request log (two POST, both 201); message ids 10 and 11 had the same name.
- **Related case:** TC-CONTACT-013

### One-character name says "Name is required"

- **Severity:** Low
- **Steps to reproduce:** type `A` in Name, fill the rest correctly, click "Send message".
- **Expected:** a message about the length (the rule is 2 to 60 characters), not "required".
- **Actual:** "Name is required", although the field is filled.
- **Evidence:** error text under Name.
- **Related case:** TC-CONTACT-004

### Errors stay visible while the user fixes the fields

- **Severity:** Low
- **Steps to reproduce:** click "Send message" on the empty form, then type valid values into all fields.
- **Expected (judgment):** an error disappears when its field becomes valid, or at least when the user edits it.
- **Actual:** all four errors and the red borders stay until the next submit. Fields look wrong while holding valid values.
- **Evidence:** observed (state read after filling the fields).
- **Related case:** TC-CONTACT-009

### Old thank-you message stays while the user starts a new message

- **Severity:** Low
- **Steps to reproduce:** send a valid message, then start typing in Name.
- **Expected (judgment):** the old "Thank you, ..." text goes away when a new message is started, or the page makes clear it is about the previous one.
- **Actual:** the text stays until the next successful or failed send.
- **Evidence:** observed.
- **Related case:** none

## Not covered

- Network and server errors: to be covered later with mocked responses (agreed). Observed with mocks: blocked request shows nothing to the user; fake 500/422 show the `detail` text.
- Server-side rules (API 422 for invalid data, GET and DELETE with roles) belong to API tests and were not checked here.
