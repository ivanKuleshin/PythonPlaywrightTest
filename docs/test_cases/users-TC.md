# Users page: manual test cases

Derived from black-box exploration through the UI on 2026-12-25.

Environment: app commit `1655755` with concurrent uncommitted app changes, Chromium
159.0.8154.113, viewport 1200x661, light color scheme. The running app restarted during
exploration; the cases below describe what was checked, not a fixed app revision.

## What the feature does (observed)

- An administrator can add an Admin or Receptionist and see the user in a table. Receptionist is
  selected by default.
- The Active switch saves immediately. A disabled receptionist cannot sign in.
- Delete asks for confirmation. The signed-in admin cannot use the switch or Delete on their own row.
- A signed-out visitor is sent to Sign in; a receptionist sees "Access denied".

## Reference values

| Item | Value |
|---|---|
| User name | A unique `M-` name, for example `M-user...` |
| Test password | `testpass123` |
| Roles | Admin, Receptionist |
| Add success | `User {username} added` |
| Delete success | `User {username} deleted` |
| Duplicate | `user {username} already exists` |
| Delete confirmation | `Delete user {username}?` |

## Common preconditions

- The app runs at `http://127.0.0.1:8765`; use a clean browser signed in as an administrator.
- Open `/admin/users`. Each case creates its own uniquely named test users. Check only those
  users, not the total number of rows.
- Delete test users in cleanup; do not delete or change another person's account or the seeded
  administrator. Use a separate browser session when a case also needs a receptionist.

## Index

| ID | Title | Priority | Suite |
|---|---|---|---|
| TC-USERS-001 | Page shows the form and own account | High | smoke |
| TC-USERS-002 | Add a user with each role | High | smoke |
| TC-USERS-003 | Empty form reports both required values | Medium | regression |
| TC-USERS-004 | Invalid username and password lengths | Medium | regression |
| TC-USERS-005 | Username with spaces is rejected | Medium | regression |
| TC-USERS-006 | Duplicate username is rejected | High | regression |
| TC-USERS-007 | Deactivate and reactivate a user | High | regression |
| TC-USERS-008 | Dismissing Delete keeps the user | Medium | regression |
| TC-USERS-009 | Confirming Delete removes the user | High | smoke |
| TC-USERS-010 | Own account controls are disabled | High | regression |
| TC-USERS-011 | Signed-out visitor is redirected to Sign in | High | regression |
| TC-USERS-012 | Receptionist cannot open Users | High | regression |
| TC-USERS-013 | Failed Add request gives feedback | High | regression |
| TC-USERS-014 | Double-click sends only one Add request | Medium | regression |
| TC-USERS-015 | Username and password at the valid length limits | Medium | regression |

---

## TC-USERS-001: Page shows the form and own account

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README; observed labels |
| Automation | Partly automated: `test_own_account_cannot_be_deactivated_or_deleted` in `tests/ui/users_page/test_users.py` checks the disabled controls, not the whole page |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open Users | Heading "Users"; empty Username and Password fields; role choices Admin and Receptionist, with Receptionist selected; "Add user" button. |
| 2 | Inspect the table and your own row | Columns Username, Role, Active, Actions; your row shows your username, Admin and a checked Active switch. |

---

## TC-USERS-002: Add a user with each role

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README; observed form reset |
| Automation | Partly automated: `test_added_user_shows_in_the_table` in `tests/ui/users_page/test_users.py` adds the default role and checks the new active user and status; it does not cover both roles or form reset |

### Preconditions

- Two distinct unique test usernames are available.

### Test data

| Username | Password | Role |
|---|---|---|
| First test username | `testpass123` | Receptionist |
| Second test username | `testpass123` | Admin |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | For each row, enter the username and password, select the role and click "Add user" | `User {username} added`; the row shows the chosen role and an enabled, checked Active switch. |
| 2 | Look at the form after each add | Username and Password are empty and Receptionist is selected. |

### Postconditions / cleanup

- Delete both test users.

---

## TC-USERS-003: Empty form reports both required values

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README (limits and field names); observed message text |
| Automation | Not automated |

### Preconditions

- The add form is empty.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click "Add user" | The error reads `Username: String should have at least 3 characters; Password: String should have at least 8 characters`. No success message is shown. |

---

## TC-USERS-004: Invalid username and password lengths

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README (limits); observed error text |
| Technique | Boundary values |
| Automation | Not automated |

### Preconditions

- Use an unused valid username and `testpass123` as the other valid field.

### Test data

| Field | Invalid value | Expected error |
|---|---|---|
| Username | `ab` | `Username: String should have at least 3 characters` |
| Username | 31 `N` characters | `Username: String should have at most 30 characters` |
| Password | 7 characters | `Password: String should have at least 8 characters` |
| Password | 65 characters | `Password: String should have at most 64 characters` |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | For each row, fill the invalid value and a valid value in the other field, then click "Add user" | The listed error is shown; the entered username stays and no success message is shown. |

### Postconditions / cleanup

- Delete any user accidentally created by the case.

---

## TC-USERS-005: Username with spaces is rejected

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README (allowed characters); observed error text |
| Automation | Not automated |

### Preconditions

- Use `testpass123` as the password.

### Test data

| Username | Expected error |
|---|---|
| Three spaces | `Username: String should match pattern '^[A-Za-z0-9._-]+$'` |
| `M user` | `Username: String should match pattern '^[A-Za-z0-9._-]+$'` |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | For each username, fill the form and click "Add user" | The listed error is shown and the username remains in the form. |

---

## TC-USERS-006: Duplicate username is rejected

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Partly automated: `tests/ui/users_page/test_users.py::test_duplicate_username_is_rejected` checks the error and row count, not the retained form input |

### Preconditions

- A unique test user already exists.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Enter that exact username and a valid password; click "Add user" | Error `user {username} already exists`; the username stays in the form and the original row remains. |

### Postconditions / cleanup

- Delete the test user.

---

## TC-USERS-007: Deactivate and reactivate a user

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Partly automated: `test_disabling_a_receptionist_revokes_the_session` and `test_re_enabled_receptionist_can_sign_in` in `tests/ui/login_page/test_login_receptionist.py` exercise the switch and sign-in effects; reload persistence of the switch is not checked there |

### Preconditions

- An active test receptionist exists with a known password. Use a separate signed-out session
  for their sign-in.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Turn off Active on the test user's row | The switch becomes unchecked. |
| 2 | Reload Users | The same test user's switch remains unchecked. |
| 3 | In the separate session, try to sign in as that user | Sign in stays open and shows `account is disabled`. |
| 4 | In the admin session, turn Active back on | The switch becomes checked. |

### Postconditions / cleanup

- Close the separate session and delete the test user.

### Notes

- Session revocation and signing in after reactivation have separate cases in `login-TC.md`.

---

## TC-USERS-008: Dismissing Delete keeps the user

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README (confirmation); observed dialog text |
| Automation | Not automated |

### Preconditions

- A test user exists.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click Delete on that user's row | A confirmation asks `Delete user {username}?`. |
| 2 | Dismiss the confirmation | The test user's row and active state remain; no deletion message is shown. |

### Postconditions / cleanup

- Delete the test user.

---

## TC-USERS-009: Confirming Delete removes the user

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README; observed dialog text |
| Automation | Partly automated: `tests/ui/users_page/test_users.py::test_deleted_user_leaves_the_table` checks deletion and status, but not the confirmation text |

### Preconditions

- A test user exists.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Click Delete on that user's row and accept `Delete user {username}?` | The row disappears and `User {username} deleted` is shown. |

---

## TC-USERS-010: Own account controls are disabled

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Automated: `tests/ui/users_page/test_users.py::test_own_account_cannot_be_deactivated_or_deleted` |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Find the signed-in admin's row | Its Active switch is checked and disabled; Delete is disabled. |

---

## TC-USERS-011: Signed-out visitor is redirected to Sign in

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Partly automated: the `users` case of `test_signed_out_visitor_of_a_staff_page_is_sent_to_login` in `tests/ui/login_page/test_login_receptionist.py` checks the redirect, not the absence of the Users form and table |

### Preconditions

- Use a separate signed-out browser session.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/admin/users` directly | Sign in opens at `/login?next=/admin/users`; the Users form and table are not shown. |

---

## TC-USERS-012: Receptionist cannot open Users

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | README |
| Automation | Partly automated: `test_receptionist_is_denied_the_users_page` in `tests/ui/login_page/test_login_receptionist.py` checks the access-denied view, not the HTTP status or absence of the form |

### Preconditions

- A test receptionist exists; sign in as that user in a separate session.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/admin/users` directly | HTTP 403, heading "Access denied", text `You do not have permission to view this page.` and link "Back to Rooms"; the Users form is not shown. |

### Postconditions / cleanup

- Close the separate session and delete the test receptionist as admin.

---

## TC-USERS-013: Failed Add request gives feedback

| Field | Value |
|---|---|
| Priority | High |
| Suite | regression |
| Source | Judgment: a failed action must be visible to the administrator |
| Automation | Automated: `test_failed_add_user_shows_an_error` (`tests/ui/users_page/test_users.py`), strict xfail while the app shows no message |

### Preconditions

- Use an unused test username. The browser can block `POST /api/users`.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Fill a valid user, block the Add request and click "Add user" | A visible error explains that adding failed; the username stays and "Add user" is enabled. |

### Notes

- Currently fails: see "A failed Add request is silent" below.

### Postconditions / cleanup

- Unblock the request; delete any test user created by a retry.

---

## TC-USERS-014: Double-click sends only one Add request

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Judgment: repeated submission should not create competing requests |
| Automation | Automated (step 1): `test_double_click_on_add_user_sends_one_request` (`tests/ui/users_page/test_users.py`), strict xfail while the button stays enabled. Step 2 is not automated |

### Preconditions

- Use an unused test username. Use browser request interception to hold Add requests and return
  a simulated error, so no user is created.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Fill a valid user, hold the Add request and double-click "Add user" | Only one `POST /api/users` is sent while the first request is pending. |
| 2 | Release the held request with an error response | "Add user" is enabled. |

### Notes

- Currently fails: two requests were observed. Responses were simulated; no duplicate user was
  created or claimed.

### Postconditions / cleanup

- Remove request interception.

---

## TC-USERS-015: Username and password at the valid length limits

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Technique | Boundary values |
| Automation | Not automated |

### Preconditions

- Choose two unused usernames using only allowed characters.

### Test data

| Username length | Password length |
|---|---|
| 3 characters | 8 characters |
| 30 characters | 64 characters |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | For each row, fill a unique username and a password of the given lengths; click "Add user" | `User {username} added` is shown and the username and password fields are cleared. |

### Postconditions / cleanup

- Delete both test users.

---

## Suspected defects

### A failed Add request is silent

- **Severity:** High
- **Steps:** Enter a valid user, block `POST /api/users`, and click "Add user".
- **Expected:** Show that the request failed and allow a retry.
- **Actual:** The input remains but no error or success is shown; the request fails in the browser.
- **Related case:** TC-USERS-013

### A double-click sends two Add requests

- **Severity:** Medium
- **Steps:** Hold `POST /api/users` and double-click "Add user".
- **Expected:** One request while the first is pending.
- **Actual:** Two requests were observed; the button remained enabled. Responses were simulated.
- **Related case:** TC-USERS-014

## Not covered / open questions

- Username case variations, special characters, and the last-active-admin rule were not verified
  here.
- Two-tab stale data, a retry after network failure, keyboard operation, visible focus, narrow
  layout and dark-theme readability were not checked.
- The switch's effect on existing sessions and deleted-user sign-in are covered in `login-TC.md`.
