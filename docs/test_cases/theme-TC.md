# Theme switcher: manual test cases

Derived from exploratory testing of the running Hotel app through the UI only (2026-12-06).
Format: [test case file template](../../.claude/skills/ui-manual-test-cases/assets/test-case-file-template.md).

## What the feature does (observed)

- A button in the page header shows the current mode: `Theme: Auto`, `Theme: Light` or `Theme: Dark`.
- It is on the login page (alone in the header) and on the Rooms page (next to `Log out`).
- Each click moves to the next mode in the cycle **Auto → Light → Dark → Auto**.
- **Auto** follows the operating system's color scheme; **Light** and **Dark** override it.
- The choice is stored in the browser's `localStorage` under the key `hotel-theme` (`auto`, `light` or `dark`). It is per browser, not per user or per server.
- The mode is also exposed as the `data-theme` attribute on `<html>` (`light` / `dark`; absent in Auto).

## Reference values

| Mode  | `<body>` background | `<body>` text color |
|-------|---------------------|---------------------|
| Light | `rgb(255, 255, 255)` | `rgb(31, 35, 40)`   |
| Dark  | `rgb(22, 24, 28)`    | `rgb(230, 230, 230)`|

Auto uses the Light row when the OS is light and the Dark row when the OS is dark.

## Common preconditions

- Hotel app is running at `http://127.0.0.1:8765` (see the `run-hotel-app` skill).
- Browser has a clean profile: `localStorage` is empty unless the case says otherwise.
- Login for cases that need it: `admin` / `hotel-demo`.

## Index

| ID            | Title                                              | Priority | Suite      |
|---------------|----------------------------------------------------|----------|------------|
| TC-THEME-001  | Default mode is Auto on first visit                | High     | smoke      |
| TC-THEME-002  | Button cycles Auto → Light → Dark → Auto           | High     | smoke      |
| TC-THEME-003  | Auto follows OS light and dark scheme              | High     | regression |
| TC-THEME-004  | Auto reacts to an OS scheme change without reload  | Medium   | regression |
| TC-THEME-005  | Light overrides a dark OS                          | High     | regression |
| TC-THEME-006  | Dark overrides a light OS                          | High     | regression |
| TC-THEME-007  | Choice persists after page reload                  | High     | smoke      |
| TC-THEME-008  | Choice carries from login page to Rooms page       | High     | regression |
| TC-THEME-009  | Choice survives log out                            | Medium   | regression |
| TC-THEME-010  | Rooms page content is themed, not only the header  | Medium   | regression |
| TC-THEME-011  | Button works with keyboard (Enter and Space)       | Medium   | regression |
| TC-THEME-012  | Invalid stored value falls back to Auto            | Medium   | regression |
| TC-THEME-013  | Stored value is updated on every click             | Low      | regression |

---

## TC-THEME-001: Default mode is Auto on first visit

| Field      | Value                |
|------------|----------------------|
| Area       | Theme                |
| Type       | UI                   |
| Priority   | High                 |
| Suite      | smoke                |
| Automation | Not automated        |

### Preconditions

- Empty `localStorage`; OS color scheme is light.

### Steps

| # | Action                                   | Expected result                                                        |
|---|------------------------------------------|------------------------------------------------------------------------|
| 1 | Open `http://127.0.0.1:8765/login`       | Login page opens                                                       |
| 2 | Look at the header button                | Button is named `Theme: Auto`                                          |
| 3 | Check the page colors                    | Light palette: background `rgb(255, 255, 255)`                         |
| 4 | Check `<html>`                           | No `data-theme` attribute                                              |

### Postconditions / cleanup

- None.

---

## TC-THEME-002: Button cycles Auto → Light → Dark → Auto

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | High          |
| Suite      | smoke         |
| Automation | Not automated |

### Preconditions

- Login page open, mode is `Theme: Auto`.

### Steps

| # | Action                  | Expected result                                                                 |
|---|-------------------------|---------------------------------------------------------------------------------|
| 1 | Click the theme button  | Button is `Theme: Light`; `data-theme="light"`; `localStorage hotel-theme` = `light` |
| 2 | Click it again          | Button is `Theme: Dark`; `data-theme="dark"`; stored value `dark`; dark palette |
| 3 | Click it again          | Button is `Theme: Auto`; `data-theme` removed; stored value `auto`              |
| 4 | Click it again          | Button is `Theme: Light` (the cycle repeats)                                    |

### Postconditions / cleanup

- Clear `localStorage`.

---

## TC-THEME-003: Auto follows OS light and dark scheme

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | High          |
| Suite      | regression    |
| Automation | Not automated |

### Preconditions

- Login page open, mode is `Theme: Auto`.

### Steps

| # | Action                                                    | Expected result                                   |
|---|-----------------------------------------------------------|---------------------------------------------------|
| 1 | Set the OS (or browser emulation) to **light**, reload    | Background `rgb(255, 255, 255)`; button `Theme: Auto` |
| 2 | Set the OS (or browser emulation) to **dark**, reload     | Background `rgb(22, 24, 28)`; button still `Theme: Auto` |

### Postconditions / cleanup

- Restore the OS scheme; clear `localStorage`.

---

## TC-THEME-004: Auto reacts to an OS scheme change without reload

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | Medium        |
| Suite      | regression    |
| Automation | Not automated |

### Preconditions

- Login page open, mode is `Theme: Auto`, OS is light.

### Steps

| # | Action                                      | Expected result                                  |
|---|---------------------------------------------|--------------------------------------------------|
| 1 | Switch the OS to dark; do **not** reload    | Page turns dark immediately; button stays `Theme: Auto` |
| 2 | Switch the OS back to light                 | Page turns light immediately                     |

### Postconditions / cleanup

- Restore the OS scheme.

---

## TC-THEME-005: Light overrides a dark OS

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | High          |
| Suite      | regression    |
| Automation | Not automated |

### Preconditions

- Login page open, mode is `Theme: Auto`, OS is **dark** (page is dark).

### Steps

| # | Action                     | Expected result                                                         |
|---|----------------------------|-------------------------------------------------------------------------|
| 1 | Click the theme button once | Button is `Theme: Light`; page becomes light (`rgb(255, 255, 255)`) even though the OS is dark |

### Postconditions / cleanup

- Restore the OS scheme; clear `localStorage`.

---

## TC-THEME-006: Dark overrides a light OS

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | High          |
| Suite      | regression    |
| Automation | Not automated |

### Preconditions

- Login page open, OS is **light**, mode is `Theme: Auto`.

### Steps

| # | Action                      | Expected result                                     |
|---|-----------------------------|-----------------------------------------------------|
| 1 | Click the theme button twice | Button is `Theme: Dark`; page is dark (`rgb(22, 24, 28)`) although the OS is light |

### Postconditions / cleanup

- Clear `localStorage`.

---

## TC-THEME-007: Choice persists after page reload

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | High          |
| Suite      | smoke         |
| Automation | Not automated |

### Preconditions

- Login page open, mode is `Theme: Auto`.

### Steps

| # | Action                    | Expected result                           |
|---|---------------------------|-------------------------------------------|
| 1 | Choose `Theme: Dark`      | Page is dark                              |
| 2 | Reload the page           | Button is still `Theme: Dark`; page is dark |
| 3 | Choose `Theme: Light`, reload | Button is still `Theme: Light`; page is light |
| 4 | Choose `Theme: Auto`, reload  | Button is still `Theme: Auto`             |

### Postconditions / cleanup

- Clear `localStorage`.

---

## TC-THEME-008: Choice carries from login page to Rooms page

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | High          |
| Suite      | regression    |
| Automation | Not automated |

### Preconditions

- Logged out; mode is `Theme: Auto`.

### Steps

| # | Action                                              | Expected result                                              |
|---|-----------------------------------------------------|--------------------------------------------------------------|
| 1 | On the login page choose `Theme: Dark`              | Page is dark                                                 |
| 2 | Log in as `admin` / `hotel-demo`                    | Rooms page opens (`/admin/rooms`)                            |
| 3 | Look at the header                                  | Button is `Theme: Dark`, next to `Log out`; page is dark     |
| 4 | Click the theme button                              | Button is `Theme: Auto`; the change applies on the Rooms page too |

### Postconditions / cleanup

- Log out; clear `localStorage`.

---

## TC-THEME-009: Choice survives log out

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | Medium        |
| Suite      | regression    |
| Automation | Not automated |

### Preconditions

- Logged in on the Rooms page.

### Steps

| # | Action                         | Expected result                                |
|---|--------------------------------|------------------------------------------------|
| 1 | Choose `Theme: Light`          | Button is `Theme: Light`                       |
| 2 | Click `Log out`                | Login page opens                               |
| 3 | Look at the header button      | Still `Theme: Light`; stored value still `light` |

### Postconditions / cleanup

- Clear `localStorage`.

---

## TC-THEME-010: Rooms page content is themed, not only the header

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | Medium        |
| Suite      | regression    |
| Automation | Not automated |

### Preconditions

- Logged in on the Rooms page with at least one room in the table (add one if needed; delete it afterwards).

### Steps

| # | Action                  | Expected result                                                                                   |
|---|-------------------------|---------------------------------------------------------------------------------------------------|
| 1 | Choose `Theme: Dark`    | Body, add-room form, inputs, table and its text all use dark colors; text is readable (no dark-on-dark) |
| 2 | Choose `Theme: Light`   | Same elements use light colors; text is readable (no light-on-light)                              |

### Postconditions / cleanup

- Delete any room created for the test; clear `localStorage`.

### Notes

- Visual check; compare form fields, table header and row text, and the `Log out` button.

---

## TC-THEME-011: Button works with keyboard (Enter and Space)

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | Medium        |
| Suite      | regression    |
| Automation | Not automated |

### Preconditions

- Rooms page open, mode is `Theme: Dark`.

### Steps

| # | Action                                   | Expected result                                              |
|---|------------------------------------------|--------------------------------------------------------------|
| 1 | Move focus to the theme button with Tab  | Button shows a visible focus indicator                       |
| 2 | Press Enter                              | Button is `Theme: Auto`; focus stays on the button           |
| 3 | Press Space                              | Button is `Theme: Light`                                     |

### Postconditions / cleanup

- Clear `localStorage`.

---

## TC-THEME-012: Invalid stored value falls back to Auto

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | Medium        |
| Suite      | regression    |
| Automation | Not automated |

### Preconditions

- Login page open; OS is light.

### Steps

| # | Action                                                     | Expected result                                                    |
|---|------------------------------------------------------------|--------------------------------------------------------------------|
| 1 | In the browser console set `localStorage['hotel-theme'] = 'banana'` | No visible change yet                                     |
| 2 | Reload the page                                            | No error; button is `Theme: Auto`; page follows the OS             |
| 3 | Click the theme button                                     | Button is `Theme: Light`; stored value is now `light`              |

### Postconditions / cleanup

- Clear `localStorage`.

### Notes

- Observed: after step 2 the invalid value remains in storage until the first click. That is harmless, not a defect.

---

## TC-THEME-013: Stored value is updated on every click

| Field      | Value         |
|------------|---------------|
| Area       | Theme         |
| Type       | UI            |
| Priority   | Low           |
| Suite      | regression    |
| Automation | Not automated |

### Preconditions

- Empty `localStorage`; login page open.

### Steps

| # | Action                  | Expected result                                  |
|---|-------------------------|--------------------------------------------------|
| 1 | Click the theme button  | `localStorage['hotel-theme']` = `light`          |
| 2 | Click it again          | `dark`                                           |
| 3 | Click it again          | `auto`                                           |

### Postconditions / cleanup

- Clear `localStorage`.

### Notes

- The storage key is an implementation detail seen from the browser; an automated test should prefer the visible label and colors and keep this check to one case.

---

## Not covered / open questions

- Flash of the wrong theme while the page loads (needs a throttled or video-based check).
- Cross-tab sync: whether a change in one tab updates an already-open second tab (not explored).
- Mobile viewport layout of the header with both buttons.
- Browsers other than Chromium.
