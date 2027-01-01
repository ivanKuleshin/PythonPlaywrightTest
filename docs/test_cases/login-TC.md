# Login and logout: manual test cases

Derived from black-box exploration of the running app through the UI (2026-12-07).
Receptionist cases and the findings noted below were checked again on 2026-12-19.

Environment: app commit `4d41c92`, Chrome 158, viewport 1280x720, light color scheme.
Receptionist exploration: app commit `ee92288`, Chrome 159.0.8154.110, viewport 1200x717,
light color scheme. Older cases and findings were not all rechecked in this session.

Scope: staff sign-in, sign-out, session changes and the role-specific landing and access rules.
The theme button on the Sign in page is covered in [`theme-TC.md`](theme-TC.md) (TC-THEME-007, 018, 019).

## What the feature does (observed)

- The Sign in page (`/login`, tab title `Hotel app - Sign in`) has "Username", "Password" and a
  "Sign in" button. The password is masked.
- Correct credentials open the Rooms page. Wrong ones show one message and keep what was typed.
- An active receptionist also signs in to Rooms. The header identifies the receptionist, the Rooms
  table is read-only, and Bookings is available. Users is hidden and direct access is denied.
- A disabled account with the correct password sees `account is disabled`. Disabling or deleting a
  receptionist ends that user's existing sessions; access is checked again on navigation or reload.
- Username and password are exact: letter case and extra spaces matter.
- Empty fields are not checked in the browser; they get the same message as wrong credentials.
- Signed out, `/admin/rooms` redirects to `/login?next=/admin/rooms`. `/` is the public home page and
  opens without signing in.
- The login lasts across reloads and new tabs, until "Log out".
- Signed in, `/login` redirects to `/admin/rooms` (the `next` address is ignored). On the public pages
  (`/`, `/about`, `/contact`) a signed-in user sees "Log out" and a "Rooms" link instead of "Staff
  sign-in". "Log out" there keeps the page and only restores the signed-out header.

## Reference values

| Item                | Value                                    |
|---------------------|------------------------------------------|
| Valid credentials   | `admin` / `hotel-demo` (defaults)        |
| Receptionist credentials | A test-created active receptionist's username and password |
| Invalid credentials | `invalid username or password`           |
| Disabled account    | `account is disabled`                    |
| Signed-out redirect | `/login?next=/admin/rooms`               |
| Login cookie        | `token`                                  |

## Common preconditions

- The app runs at `http://127.0.0.1:8765`. Use this host, not `localhost`: the login belongs to one exact
  host.
- Signed out (no `token` cookie), on `/login`, unless the case says otherwise.
- "Signed in" means a login of the case's own, so that logging out does not affect other cases.
- Receptionist cases use a uniquely named test user, created with a known password. Delete only that
  user in cleanup. Use a separate browser session for the administrator where both roles are needed.

## Index

| ID           | Title                                             | Priority | Suite      | Automated |
|--------------|---------------------------------------------------|----------|------------|-----------|
| TC-LOGIN-001 | Sign in with valid credentials                    | High     | smoke      | Yes |
| TC-LOGIN-002 | Wrong password is rejected                        | High     | smoke      | Yes |
| TC-LOGIN-003 | Other invalid credentials are rejected            | Medium   | regression | Yes |
| TC-LOGIN-004 | Sign in works after a failed attempt              | Medium   | regression | Yes |
| TC-LOGIN-005 | Sign in with the keyboard only                    | Medium   | regression | Yes |
| TC-LOGIN-006 | Password is masked                                | Medium   | regression | Yes |
| TC-LOGIN-007 | Signed-out visitor is sent to Sign in, then back  | High     | smoke      | Yes |
| TC-LOGIN-008 | Invalid login cookie is not accepted              | Medium   | regression | Yes |
| TC-LOGIN-009 | External `next` address is ignored                | High     | regression | Yes |
| TC-LOGIN-010 | Login survives reload and a new tab               | Medium   | regression | Yes |
| TC-LOGIN-011 | Log out ends the access                           | High     | smoke      | Yes |
| TC-LOGIN-012 | Old login cookie is rejected after logout         | Medium   | regression | Yes |
| TC-LOGIN-013 | Login cookie is hidden from page scripts          | Low      | regression | Yes |
| TC-LOGIN-014 | Sign in page layout and error readability         | Low      | regression | No |
| TC-LOGIN-015 | Public pages offer "Log out" and "Rooms" to a signed-in user | High | smoke   | Yes |
| TC-LOGIN-016 | Sign in page redirects a signed-in user to Rooms  | Medium   | regression | Yes |
| TC-LOGIN-017 | Staff header links to the public home page        | Medium   | smoke      | Yes |
| TC-LOGIN-018 | Receptionist signs in                             | High     | smoke      | Yes |
| TC-LOGIN-019 | Receptionist's wrong password is rejected         | High     | regression | Yes |
| TC-LOGIN-020 | Disabled receptionist cannot sign in               | High     | regression | Yes |
| TC-LOGIN-021 | Re-enabled receptionist can sign in               | High     | regression | Yes |
| TC-LOGIN-022 | Disabling a receptionist revokes the session      | High     | regression | Yes |
| TC-LOGIN-023 | Receptionist cannot open Users                    | High     | regression | Yes |
| TC-LOGIN-024 | Receptionist returns to Bookings after sign-in    | High     | regression | Yes |
| TC-LOGIN-025 | Receptionist logout ends access                   | High     | regression | Yes |
| TC-LOGIN-026 | Receptionist sees rooms without management controls | High   | regression | Yes |
| TC-LOGIN-027 | Deleting a receptionist revokes the session       | High     | regression | Yes |

---

## TC-LOGIN-001: Sign in with valid credentials

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | smoke         |
| Source     | README        |
| Automation | Automated: step 2 by `test_login_with_valid_credentials`; step 1 (masked password) by `test_password_stays_masked` (`tests/ui/login_page/test_login.py`) |
| Fault injection | Checked: `test_login_with_valid_credentials` (wrong password; click skipped; login URL expected) and `test_password_stays_masked` (`text` expected; valid credentials, no error). All failed. |

### Preconditions

- Common preconditions.

### Steps

| # | Action                           | Expected result                                              |
|---|----------------------------------|--------------------------------------------------------------|
| 1 | Enter `admin` and `hotel-demo`   | The password shows as dots                                   |
| 2 | Press "Sign in"                  | `/admin/rooms` opens with the heading "Rooms" and "Log out"  |

### Postconditions / cleanup

- Log out.

---

## TC-LOGIN-002: Wrong password is rejected

| Field      | Value                                                                           |
|------------|---------------------------------------------------------------------------------|
| Priority   | High                                                                            |
| Suite      | smoke                                                                           |
| Source     | README (no access); Observed (message)                                          |
| Automation | Automated: step 1 by row `valid-username-wrong-password` (`tests/ui/login_page/test_login.py`, marked `regression`); step 2 by `test_failed_login_does_not_grant_access` |
| Fault injection | Checked: row `valid-username-wrong-password` (message changed; valid credentials used) and `test_failed_login_does_not_grant_access` (valid password; wrong `next` expected). All failed. |

### Preconditions

- Common preconditions.

### Steps

| # | Action                                   | Expected result                                                                       |
|---|------------------------------------------|---------------------------------------------------------------------------------------|
| 1 | Enter `admin` and `wrong-password`, press "Sign in" | `invalid username or password`; URL stays `/login`; both fields keep their text |
| 2 | Open `/admin/rooms`                      | Redirected to `/login?next=/admin/rooms`                                              |

### Postconditions / cleanup

- None.

---

## TC-LOGIN-003: Other invalid credentials are rejected

| Field      | Value                                                                                        |
|------------|----------------------------------------------------------------------------------------------|
| Priority   | Medium                                                                                       |
| Suite      | regression                                                                                   |
| Source     | Observed                                                                                     |
| Technique  | Equivalence partitioning                                                                     |
| Automation | Automated: all rows (`tests/ui/login_page/test_login.py`, `test_login_with_invalid_credentials`) |
| Fault injection | Checked: original rows (message changed; valid credentials used; rooms URL expected) and the non-English rows (message changed; valid credentials used). All failed. |

### Preconditions

- Common preconditions.

### Test data

| Username              | Password                  | Why                        | Automated |
|-----------------------|---------------------------|----------------------------|-----------|
| `no-such-user`        | `hotel-demo`              | unknown user               | yes       |
| (empty)               | (empty)                   | nothing entered            | yes       |
| three spaces          | three spaces              | blank values               | yes       |
| `admin`               | (empty)                   | no password                | yes       |
| (empty)               | `hotel-demo`              | no username                | yes       |
| `ADMIN`               | `hotel-demo`              | username case              | yes       |
| `admin`               | `HOTEL-DEMO`              | password case              | yes       |
| ` admin ` (spaces)    | `hotel-demo`              | padded username            | yes       |
| `admin`               | ` hotel-demo ` (spaces)   | padded password            | yes       |
| 5000 × `a`            | 5000 × `b`                | very long values           | yes       |
| `!@#$%^&*()"'<>`      | `!@#$%^&*()"'<>`        | special characters         | yes       |
| `admin`               | `é`                       | non-English password       | yes       |
| `админ😀`             | `hotel-demo`              | non-English username       | yes       |
| `admin`               | `hotel-demo😀`            | emoji in password          | yes       |

### Steps

| # | Action                                  | Expected result                                          |
|---|-----------------------------------------|----------------------------------------------------------|
| 1 | Enter the row's values, press "Sign in" | `invalid username or password`; URL stays `/login`       |

### Postconditions / cleanup

- None.

### Notes

- The three non-English rows were rechecked on 2026-12-19; the earlier 500 response was not reproduced.

---

## TC-LOGIN-004: Sign in works after a failed attempt

| Field      | Value         |
|------------|---------------|
| Priority   | Medium        |
| Suite      | regression    |
| Source     | Observed      |
| Automation | Automated (`tests/ui/login_page/test_login.py`, `test_login_works_after_failed_attempt`) |
| Fault injection | Checked: 2nd login with a wrong password; login URL expected. Both failed. |

### Preconditions

- Common preconditions.

### Steps

| # | Action                                              | Expected result                |
|---|-----------------------------------------------------|--------------------------------|
| 1 | Enter `admin` and `wrong-password`, press "Sign in" | `invalid username or password` |
| 2 | Replace the password with `hotel-demo`, press "Sign in" | The Rooms page opens       |

### Postconditions / cleanup

- Log out.

---

## TC-LOGIN-005: Sign in with the keyboard only

| Field      | Value         |
|------------|---------------|
| Priority   | Medium        |
| Suite      | regression    |
| Source     | Observed      |
| Automation | Automated (`tests/ui/login_page/test_login.py`, step 1 by `test_tab_moves_through_the_login_form_in_order`, step 3 by `test_login_with_keyboard_only`) |
| Fault injection | Checked: `test_login_with_keyboard_only` (Tab pressed instead of the submit key; wrong password; login URL expected) and `test_tab_moves_through_the_login_form_in_order` (extra Tab; wrong field expected). All failed. |

### Preconditions

- Common preconditions; page freshly loaded.

### Test data

| Submit with                            |
|----------------------------------------|
| Enter in "Username" (both fields filled) |
| Enter in "Password"                    |
| Enter on the "Sign in" button          |
| Space on the "Sign in" button          |

### Steps

| # | Action                               | Expected result                                            |
|---|--------------------------------------|------------------------------------------------------------|
| 1 | Put focus on the theme button, press Tab three times | Focus moves: Username, Password, "Sign in"  |
| 2 | Fill both fields with valid values   | The values are in the fields                               |
| 3 | Move focus as the row says, submit   | The Rooms page opens                                       |

### Postconditions / cleanup

- Log out.

### Notes

- Four navigation links (Home, About, Contact, Sign-in) come before the theme button in the Tab order.

---

## TC-LOGIN-006: Password is masked

| Field      | Value         |
|------------|---------------|
| Priority   | Medium        |
| Suite      | regression    |
| Source     | Observed      |
| Automation | Automated (`tests/ui/login_page/test_login.py`, `test_password_stays_masked`; step 1 is the same check on the unchanged field type) |
| Fault injection | Checked: `text` expected instead of `password`; valid credentials used (no error). Both failed. |

### Preconditions

- Common preconditions.

### Steps

| # | Action                                      | Expected result                                      |
|---|---------------------------------------------|------------------------------------------------------|
| 1 | Type a value in "Password"                  | Only dots are shown                                  |
| 2 | Press "Sign in" with a wrong username       | The error appears; the password is still dots        |

### Postconditions / cleanup

- None.

---

## TC-LOGIN-007: Signed-out visitor is sent to Sign in, then back

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | smoke         |
| Source     | README (redirect); Observed (`next` and return) |
| Automation | Automated (`tests/ui/login_page/test_login.py`, step 1 by `test_signed_out_visitor_is_sent_to_login`, step 2 by `test_login_returns_to_the_requested_page`) |
| Fault injection | Checked: `test_signed_out_visitor_is_sent_to_login` (login page opened instead; wrong `next`; table count 1) and `test_login_returns_to_the_requested_page` (wrong password; login URL expected). All failed. |

### Preconditions

- Signed out.

### Test data

- Start address: `/admin/rooms`, `/admin/rooms?x=1`

### Steps

| # | Action                 | Expected result                                                   |
|---|------------------------|-------------------------------------------------------------------|
| 1 | Open the start address | `/login?next=/admin/rooms` with the sign-in form; no rooms table  |
| 2 | Sign in                | The Rooms page opens                                              |

### Postconditions / cleanup

- Log out.

### Notes

- The server answers a signed-out `/admin/rooms` with status 307 and an empty body, so the page content
  is never sent.

---

## TC-LOGIN-008: Invalid login cookie is not accepted

| Field      | Value         |
|------------|---------------|
| Priority   | Medium        |
| Suite      | regression    |
| Source     | README        |
| Automation | Automated (`tests/ui/login_page/test_login.py`, `test_invalid_login_cookie_is_not_accepted`) |
| Fault injection | Checked: a valid token set instead of `garbage`; wrong `next` expected. Both failed. |

### Preconditions

- A cookie `token` with the value `garbage` set for `127.0.0.1`.

### Steps

| # | Action              | Expected result                          |
|---|---------------------|------------------------------------------|
| 1 | Open `/admin/rooms` | Redirected to `/login?next=/admin/rooms` |

### Postconditions / cleanup

- Clear cookies.

---

## TC-LOGIN-009: External `next` address is ignored

| Field      | Value                     |
|------------|---------------------------|
| Priority   | High                      |
| Suite      | regression                |
| Source     | Observed                  |
| Automation | Automated (`tests/ui/login_page/test_login.py`, `test_login_ignores_external_next_address`) |
| Fault injection | Checked: wrong password; external URL expected after sign in. Both failed. |

### Preconditions

- Signed out.

### Test data

- `next` value: `https://example.invalid/`, `javascript:alert(1)`, `example.invalid`, empty

### Steps

| # | Action                          | Expected result                                      |
|---|---------------------------------|------------------------------------------------------|
| 1 | Open `/login?next=<value>`      | The sign-in form is shown                            |
| 2 | Sign in                         | `/admin/rooms` on the app opens                      |

### Postconditions / cleanup

- Log out.

### Notes

- Other forms of an external address are **not** ignored: see the first suspected defect. Add them to the
  test data once it is fixed.

---

## TC-LOGIN-010: Login survives reload and a new tab

| Field      | Value         |
|------------|---------------|
| Priority   | Medium        |
| Suite      | regression    |
| Source     | Observed      |
| Automation | Automated (`tests/ui/login_page/test_login.py`, `test_login_survives_reload`, `test_login_is_shared_with_a_new_tab`) |
| Fault injection | Checked: cookies cleared before the reload and before the new tab; login page opened instead of reload; login URL expected in the new tab. All failed. |

### Preconditions

- Signed in, on `/admin/rooms`.

### Steps

| # | Action                          | Expected result             |
|---|---------------------------------|-----------------------------|
| 1 | Reload the page                 | The Rooms page is shown     |
| 2 | Open `/admin/rooms` in a new tab | The Rooms page is shown    |

### Postconditions / cleanup

- Close the new tab; log out.

---

## TC-LOGIN-011: Log out ends the access

| Field      | Value            |
|------------|------------------|
| Priority   | High             |
| Suite      | smoke            |
| Source     | README           |
| Technique  | State transition |
| Automation | Automated (`tests/ui/login_page/test_login.py`, `test_logout_opens_the_login_page`, `test_back_after_logout_shows_the_login_page`, `test_rooms_page_redirects_after_logout`) |
| Fault injection | Checked: logout skipped in all three tests; rooms URL expected after logout; Back replaced by Forward; wrong `next` expected. All failed. |

### Preconditions

- Signed in through the Sign in page, on `/admin/rooms`.

### Steps

| # | Action                       | Expected result                                |
|---|------------------------------|------------------------------------------------|
| 1 | Press "Log out"              | The Sign in page opens                         |
| 2 | Press the browser's Back button | The Sign in page is shown, not the rooms    |
| 3 | Open `/admin/rooms`          | Redirected to `/login?next=/admin/rooms`       |

### Postconditions / cleanup

- None.

---

## TC-LOGIN-012: Old login cookie is rejected after logout

| Field      | Value         |
|------------|---------------|
| Priority   | Medium        |
| Suite      | regression    |
| Source     | Observed      |
| Automation | Automated (`tests/ui/login_page/test_login.py`, step 1 by `test_logout_removes_the_token_cookie`, step 2 by `test_old_login_cookie_is_rejected_after_logout`) |
| Fault injection | Checked: logout skipped in both tests; cookie check inverted; old cookie not put back; wrong `next` expected. All failed. |

### Preconditions

- Signed in; the value of the `token` cookie is noted.

### Steps

| # | Action                                              | Expected result                          |
|---|-----------------------------------------------------|------------------------------------------|
| 1 | Press "Log out"                                     | The `token` cookie is removed            |
| 2 | Put the noted cookie back and open `/admin/rooms`   | Redirected to `/login?next=/admin/rooms` |

### Postconditions / cleanup

- Clear cookies.

---

## TC-LOGIN-013: Login cookie is hidden from page scripts

| Field      | Value                                  |
|------------|----------------------------------------|
| Priority   | Low                                    |
| Suite      | regression                             |
| Source     | README (`token` cookie); Observed (attributes) |
| Automation | Automated (`tests/ui/login_page/test_login.py`): step 1 by `test_login_cookie_attributes`, step 2 by `test_login_cookie_is_hidden_from_page_scripts`, step 3 by `test_web_storage_holds_no_token_or_password` |
| Fault injection | Checked: other `SameSite` and path expected; extra script-readable cookie added and token expected in `document.cookie`; token and password written to storage. All failed. |

### Preconditions

- Signed in.

### Steps

| # | Action                                      | Expected result                                     |
|---|---------------------------------------------|-----------------------------------------------------|
| 1 | Inspect the `token` cookie in DevTools      | `HttpOnly`, `SameSite=Strict`, `Path=/`, session cookie |
| 2 | Evaluate `document.cookie` in the console   | `token` is not listed                               |
| 3 | Inspect local and session storage           | Neither holds the token or the password             |

### Postconditions / cleanup

- Log out.

---

## TC-LOGIN-014: Sign in page layout and error readability

| Field      | Value                              |
|------------|------------------------------------|
| Priority   | Low                                |
| Suite      | regression                         |
| Source     | Observed                           |
| Automation | Manual only (layout, readability)  |

### Preconditions

- Common preconditions, with the viewport and device color scheme from the table.

### Test data

| Viewport | Color scheme |
|----------|--------------|
| 1280x720 | light        |
| 1280x720 | dark         |
| 375x700  | light        |

### Steps

| # | Action                                       | Expected result                                                                            |
|---|----------------------------------------------|--------------------------------------------------------------------------------------------|
| 1 | Enter 100 × `a` and `x`, press "Sign in"     | Fields, button and red error text are readable, nothing overlaps, no sideways scrolling    |

### Postconditions / cleanup

- Restore the viewport and color scheme.

---

## TC-LOGIN-015: Public pages offer "Log out" and "Rooms" to a signed-in user

| Field      | Value            |
|------------|------------------|
| Priority   | High             |
| Suite      | smoke (steps 1 and 4), regression (steps 2 and 3) |
| Source     | README (public header); decision after the former suspected defects |
| Technique  | State transition |
| Automation | Automated for the Home page (`tests/ui/home_page/test_home.py`: `test_signed_in_user_sees_logout_and_rooms_on_home_page` and `test_signed_out_visitor_sees_sign_in_on_home_page`; `tests/ui/login_page/test_logout.py`: `test_logout_on_home_page_keeps_the_page_and_restores_the_signed_out_header`, `test_rooms_page_redirects_after_logout_on_home_page`) and for the About and Contact pages (`tests/ui/test_info_pages.py`, cases `about` and `contact`: step 1 by `test_signed_in_user_sees_logout_and_rooms_on_info_page`, step 2 by `test_logout.py`, `test_logout_on_info_page_keeps_the_page_and_restores_the_signed_out_header`, step 3 by `test_logout.py`, `test_rooms_page_redirects_after_logout_on_info_page`, step 4 by `test_signed_out_visitor_sees_sign_in_on_info_page`) |

### Preconditions

- Step 1-3: signed in through the Sign in page. Step 4: signed out.

### Test data

- Public page: `/`, `/about`, `/contact`

### Steps

| # | Action                                  | Expected result                                                                 |
|---|-----------------------------------------|---------------------------------------------------------------------------------|
| 1 | Open the public page (signed in)        | The header shows "Log out" and a "Rooms" link; no "Sign-in" link          |
| 2 | Press "Log out"                         | The page stays open at the same address; the header shows "Sign-in" (to `/login`), no "Log out" and no "Rooms" link, without a reload |
| 3 | Open `/admin/rooms`                     | Redirected to `/login?next=/admin/rooms`                                        |
| 4 | Signed out: open the public page        | "Sign-in" is shown; no "Log out" button and no "Rooms" link               |

### Postconditions / cleanup

- Log out (step 1 only).

---

## TC-LOGIN-016: Sign in page redirects a signed-in user to Rooms

| Field      | Value            |
|------------|------------------|
| Priority   | Medium           |
| Suite      | regression       |
| Source     | README (pages); decision after the former suspected defect |
| Technique  | State transition |
| Automation | Automated: `test_login_page_redirects_signed_in_user_to_rooms` (`tests/ui/login_page/test_login.py`) |

### Preconditions

- Signed in through the Sign in page.

### Test data

- Path: `/login` (`/login?next=/admin/bookings` also lands on `/admin/rooms`, checked by hand)

### Steps

| # | Action                | Expected result                                        |
|---|-----------------------|--------------------------------------------------------|
| 1 | Open `/login`         | `/admin/rooms` opens with the heading "Rooms"; the form is not shown |

### Postconditions / cleanup

- Log out.

---

## TC-LOGIN-017: Staff header links to the public home page

| Field      | Value            |
|------------|------------------|
| Priority   | Medium           |
| Suite      | smoke            |
| Source     | Decision (a signed-in user needs a way to the public pages without typing an address) |
| Automation | Automated: `test_staff_home_link_opens_the_public_home_page` (`tests/ui/home_page/test_home.py`) |

### Preconditions

- Signed in through the Sign in page, on `/admin/rooms`.

### Steps

| # | Action             | Expected result                                                                 |
|---|--------------------|---------------------------------------------------------------------------------|
| 1 | Press "Home"       | `/` opens; the header shows "Log out" and the "Rooms" link; About and Contact are linked |

### Postconditions / cleanup

- Log out.

---

## TC-LOGIN-018: Receptionist signs in

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | smoke         |
| Source     | README (roles); Observed (landing page and header) |
| Automation | Automated: `test_receptionist_signs_in` (`tests/ui/login_page/test_login_receptionist.py`); the read-only header and table also by `test_receptionist_sees_rooms_read_only` (`tests/ui/rooms_page/test_rooms.py`) |
| Fault injection | Checked: `test_receptionist_signs_in` (wrong password; `Admin` label expected). Both failed. |

### Preconditions

- Common preconditions; an active receptionist with known credentials exists.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Enter the receptionist's username and password and press "Sign in" | `/admin/rooms` opens with "Rooms", "Log out", and `Signed in as <username> (Receptionist)` |

### Postconditions / cleanup

- Log out and delete the test user.

---

## TC-LOGIN-019: Receptionist's wrong password is rejected

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | regression    |
| Source     | README (login errors); Observed (page behavior) |
| Automation | Automated (`tests/ui/login_page/test_login_receptionist.py`): step 1 by `test_receptionist_wrong_password_is_rejected`, step 2 by `test_receptionist_wrong_password_does_not_grant_access` |
| Fault injection | Checked: other message expected; correct password used; other `next` expected; Rooms not opened. All failed. |

### Preconditions

- Common preconditions; an active receptionist with known credentials exists.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Enter the receptionist's username and a wrong password, then press "Sign in" | `invalid username or password` appears and the URL stays `/login` |
| 2 | Open `/admin/rooms` | The sign-in page opens at `/login?next=/admin/rooms` |

### Postconditions / cleanup

- Delete the test user using an administrator session.

---

## TC-LOGIN-020: Disabled receptionist cannot sign in

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | regression    |
| Source     | README (login errors); Observed (page behavior) |
| Automation | Automated (`tests/ui/login_page/test_login_receptionist.py`): step 1 by `test_disabled_receptionist_cannot_sign_in`, step 2 by `test_disabled_receptionist_gets_no_access`. The account is disabled through the API |
| Fault injection | Checked: other message or URL expected; other `next` expected; Rooms not opened. All failed. |

### Preconditions

- Common preconditions; a disabled receptionist with known credentials exists.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Enter the receptionist's username and correct password and press "Sign in" | `account is disabled` appears and the URL stays `/login` |
| 2 | Open `/admin/rooms` | The sign-in page opens at `/login?next=/admin/rooms` |

### Postconditions / cleanup

- Delete the test user using an administrator session.

---

## TC-LOGIN-021: Re-enabled receptionist can sign in

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | regression    |
| Source     | README (active accounts); Observed (error and recovery) |
| Technique  | State transition |
| Automation | Automated: `test_re_enabled_receptionist_can_sign_in` (`tests/ui/login_page/test_login_receptionist.py`). The administrator works on the Users page in a second browser session |
| Fault injection | Checked: account left disabled; second click skipped; switch expected off. All failed. |

### Preconditions

- A disabled receptionist with known credentials exists; the receptionist is signed out on `/login`.
- An administrator is signed in to `/admin/users` in a separate browser session.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | In the receptionist session, enter the correct credentials and press "Sign in" | `account is disabled` appears |
| 2 | In the administrator session, turn on "Active" for that receptionist | The receptionist's "Active" switch is on |
| 3 | In the receptionist session, press "Sign in" again without changing the credentials | `/admin/rooms` opens and the header says `Signed in as <username> (Receptionist)` |

### Postconditions / cleanup

- Log out the receptionist; delete the test user in the administrator session.

---

## TC-LOGIN-022: Disabling a receptionist revokes the session

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | regression    |
| Source     | README (token revocation); Observed (redirect and re-enable behavior) |
| Technique  | State transition |
| Automation | Automated (`tests/ui/login_page/test_login_receptionist.py`): steps 1-2 by `test_disabling_a_receptionist_revokes_the_session`, steps 3-4 by `test_re_enabling_does_not_restore_a_revoked_session`. The administrator works on the Users page in a second browser session |
| Fault injection | Checked: account not disabled; reload skipped; other `next` expected; re-enable skipped; opposite switch state expected. All failed. |

### Preconditions

- An active test receptionist is signed in on `/admin/rooms`.
- An administrator is signed in to `/admin/users` in a separate browser session.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | In the administrator session, turn off "Active" for the receptionist | The receptionist's "Active" switch is off |
| 2 | In the receptionist session, reload Rooms | The sign-in page opens at `/login?next=/admin/rooms` |
| 3 | In the administrator session, turn "Active" back on | The receptionist's "Active" switch is on |
| 4 | In the receptionist session, open `/admin/rooms` without signing in again | The sign-in page opens at `/login?next=/admin/rooms`; the old session is not restored |

### Postconditions / cleanup

- Delete the test user in the administrator session.

---

## TC-LOGIN-023: Receptionist cannot open Users

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | regression    |
| Source     | README (admin-only page); Observed (sign-in return and page text) |
| Automation | Automated (`tests/ui/login_page/test_login_receptionist.py`): step 1 by row `users` of `test_signed_out_visitor_of_a_staff_page_is_sent_to_login`, step 2 by `test_receptionist_is_denied_the_users_page`, step 3 by `test_receptionist_goes_back_to_rooms_from_access_denied` (`tests/ui/users_page/test_users.py`) |
| Fault injection | Checked: other `next` expected; page not opened; `Admin` label expected; admin signed in; link not clicked; other URL expected. All failed. |

### Preconditions

- An active receptionist with known credentials exists; the receptionist is signed out.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Open `/admin/users` | The sign-in page opens at `/login?next=/admin/users` |
| 2 | Sign in with the receptionist's credentials | `/admin/users` shows "Access denied" and `You do not have permission to view this page.`; there is no "Users" navigation link |
| 3 | Press "Back to Rooms" | `/admin/rooms` opens |

### Postconditions / cleanup

- Log out and delete the test user.

### Notes

- The denied page returns HTTP 403.

---

## TC-LOGIN-024: Receptionist returns to Bookings after sign-in

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | regression    |
| Source     | README (staff pages); Observed (return after sign-in) |
| Automation | Automated (`tests/ui/login_page/test_login_receptionist.py`): step 1 by row `bookings` of `test_signed_out_visitor_of_a_staff_page_is_sent_to_login`, step 2 by `test_receptionist_returns_to_bookings_after_sign_in` |
| Fault injection | Checked: other `next` expected; page not opened; Bookings not requested before sign-in; `Admin` label expected. All failed. |

### Preconditions

- An active receptionist with known credentials exists; the receptionist is signed out.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Open `/admin/bookings` | The sign-in page opens at `/login?next=/admin/bookings` |
| 2 | Sign in with the receptionist's credentials | `/admin/bookings` opens with "Bookings" and `Signed in as <username> (Receptionist)` |

### Postconditions / cleanup

- Log out and delete the test user.

---

## TC-LOGIN-025: Receptionist logout ends access

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | regression    |
| Source     | README (logout and protected pages); Observed (Back) |
| Automation | Automated (`tests/ui/login_page/test_login_receptionist.py`): `test_receptionist_logout_opens_the_login_page`, `test_receptionist_back_after_logout_shows_the_login_page`, `test_receptionist_cannot_open_bookings_after_logout` |
| Fault injection | Checked: logout skipped; other URL or `next` expected; Back replaced by Forward. All failed. |

### Preconditions

- A test receptionist is signed in on `/admin/rooms`.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Press "Log out" | `/login` opens |
| 2 | Press the browser's Back button | The sign-in page appears at `/login?next=/admin/rooms`; the rooms table is not shown |
| 3 | Open `/admin/bookings` | The sign-in page opens at `/login?next=/admin/bookings` |

### Postconditions / cleanup

- Delete the test user using an administrator session.

---

## TC-LOGIN-026: Receptionist sees rooms without management controls

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | regression    |
| Source     | README (Rooms page); Observed (row values) |
| Automation | Automated: `test_receptionist_sees_rooms_read_only` (`tests/ui/rooms_page/test_rooms.py`) |
| Fault injection | Checked: other price expected; "Add room" button expected. Both failed. |

### Preconditions

- An active test receptionist with known credentials exists; the receptionist is signed out.
- A test room `M-L261219`, type Double, price 120, not accessible, max guests 2, with no amenities exists.
  Use a different unique room number if this one is already taken.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | Sign in as the receptionist | `/admin/rooms` shows the test room's number, `Double`, `$120`, `No`, `2` and `—`; there is no "Add room" form, "Actions" column, "Edit" or "Delete" button |

### Postconditions / cleanup

- Log out; delete the test room and test user using an administrator session.

---

## TC-LOGIN-027: Deleting a receptionist revokes the session

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | regression    |
| Source     | README (token revocation and login errors); Observed (redirect and error) |
| Technique  | State transition |
| Automation | Automated (`tests/ui/login_page/test_login_receptionist.py`): steps 1-2 by `test_deleting_a_receptionist_revokes_the_session`, step 3 by `test_deleted_receptionist_cannot_sign_in_again`. The administrator works on the Users page in a second browser session |
| Fault injection | Checked: user not deleted; other `next` expected; other message expected; user disabled instead of deleted; other "deleted" message expected; row still expected. All failed. |

### Preconditions

- An active test receptionist with known credentials is signed in.
- An administrator is signed in to `/admin/users` in a separate browser session.

### Steps

| # | Action | Expected result |
|---|--------|-----------------|
| 1 | In the administrator session, delete the test receptionist and confirm | `User <username> deleted` appears; the user's row is gone |
| 2 | In the receptionist session, open `/admin/rooms` | The sign-in page opens at `/login?next=/admin/rooms` |
| 3 | Enter the deleted user's former credentials and press "Sign in" | `invalid username or password` appears and the sign-in page remains open |

### Postconditions / cleanup

- The test user is already deleted. Clear the receptionist session's cookies.

---

## Automation checks (fault injection)

An automated test that passes proves little until it is seen to fail. For each case marked "Fault
injection" above, every test was run on a temporary copy with at least two deliberate faults (a changed
expected value, a skipped action, a wrong password). Each fault had to fail the test; the unchanged copy
passed. The copy was deleted afterwards. The faults were put in the tests, not in the app, so checks that
need an app change (for example a missing redirect) are not covered.

A fault that left a test passing was fixed in the test. Expecting the sign-in URL after a successful sign in
passed at once, because the page was still `/login` when the check ran. `test_login_with_valid_credentials`,
`test_login_works_after_failed_attempt` and `test_login_with_keyboard_only` now check the rooms header first and
the URL after it.

The logout cleanup was checked by hand: a token from a test's own sign in is revoked after the test, and a
revoked token gets a 307 redirect to the sign-in page on `/admin/rooms`.

## Suspected defects

### Sign in can redirect to another website (open redirect)

- **Severity:** High
- **Steps to reproduce:** 1. Signed out, open `/login?next=//example.invalid/x`. 2. Sign in with valid
  credentials.
- **Expected:** `/admin/rooms` opens (judgment: a crafted link must not send a signed-in admin to
  another site).
- **Actual:** The browser leaves the app for `http://example.invalid/x`. The same happens with
  `next=/%5Cexample.invalid/x` and `next=%2F%2Fexample.invalid%2Fy`.
- **Evidence:** Final URL, with a stand-in page served for `example.invalid`. Reproduced with a
  receptionist on 2026-12-19.
- **Related case:** TC-LOGIN-009

### Non-English credentials used to cause a silent server error (not reproduced)

- **Earlier observation:** `POST /api/auth/login` returned 500 without a message for `é`, `админ😀`
  and `hotel-demo😀`.
- **2026-12-19:** Each of those inputs returned 401 and showed `invalid username or password`.
- **Related case:** TC-LOGIN-003

### Failed sign-in is silent when the request is blocked or returns 503

- **Severity:** Medium
- **Steps to reproduce:** Block the sign-in request, or simulate a 503 response, then press "Sign in".
- **Expected:** A message says that sign-in failed (judgment).
- **Earlier observation:** No message was shown. This part was not rechecked on 2026-12-19.
- **Related case:** none
- **Automation:** the blocked request only: `test_blocked_sign_in_shows_an_error`
  (`tests/ui/login_page/test_login.py`), strict xfail while the app shows no message. Reproduced on
  Chromium and WebKit.

### `next` accepts pages that are not pages

- **Severity:** Low
- **Steps to reproduce:** Sign in from `/login?next=/api/health` or `/login?next=/nope`.
- **Expected:** `/admin/rooms` (judgment).
- **Actual:** Raw JSON is shown; for `/nope` it is `{"detail":"Not Found"}`.
- **Evidence:** Final URL and page text.
- **Related case:** TC-LOGIN-009

### Slow sign in can be submitted twice

- **Severity:** Low
- **Steps to reproduce:** 1. Slow the network (DevTools throttling, or start the app with
  `HOTEL_LATENCY_MS=1500`). 2. Double click "Sign in", or press
  Enter twice.
- **Expected:** One request, and some sign that it is in progress (judgment).
- **Actual:** Two requests; the button stays enabled and nothing shows progress. The user still ends up
  on Rooms.
- **Evidence:** Two `POST /api/auth/login` requests.
- **Related case:** none

### Failed logout is silent

- **Severity:** Low
- **Steps to reproduce:** 1. Signed in, block `/api/auth/logout`. 2. Press "Log out".
- **Expected:** A message that logout failed (judgment).
- **Actual:** Nothing happens; the user stays signed in.
- **Evidence:** URL stays `/admin/rooms`, cookie still present.
- **Related case:** TC-LOGIN-011

### Public pages and Sign in page ignore that the user is signed in (fixed)

- Fixed: the public header shows "Log out" and a "Rooms" link instead of "Sign-in" when the user is
  signed in (TC-LOGIN-015), and `/login` redirects a signed-in user to `/admin/rooms` (TC-LOGIN-016).

### Lost login is not followed by a redirect

- **Severity:** Low
- **Steps to reproduce:** 1. Signed in on Rooms, delete the `token` cookie. 2. Fill the form and press
  "Add room".
- **Expected:** Redirect to the Sign in page (judgment).
- **Actual:** The Rooms page stays and shows `authentication required`. No room is added.
- **Evidence:** Message on the page; `GET /api/rooms` stayed empty.
- **Related case:** none

## Not covered / open questions

- Firefox and Safari. Only Chrome was used.
- Whether the login survives a full browser restart.
- Non-default `HOTEL_ADMIN_USER` / `HOTEL_ADMIN_PASSWORD` values.
- The login and logout API on its own (API testing).
- Multiple simultaneous receptionist sessions and role changes while signed in.
- Booking creation, editing and cancellation by a receptionist; this file checks access to the page,
  not booking workflows.
- Older cases and suspected defects not specifically noted as rechecked on 2026-12-19 remain historical
  observations, not newly verified results.

## Won't do (accepted)

- Lockout or rate limiting after wrong passwords (none was seen), password reset, "remember me".
- Accessibility beyond basic keyboard use.
