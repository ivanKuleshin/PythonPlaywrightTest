# Theme switcher on the Rooms page: manual test cases

Derived from black-box exploration of the running app through the UI (2026-12-07).

Environment: app commit `f9ebb5b`, Chrome 158, viewport 1280x720. "Device scheme" below means the
browser's light/dark setting (in Chrome DevTools: Rendering → Emulate CSS `prefers-color-scheme`).

## What the feature does (observed)

- The Rooms page header has one button, left of "Log out", that shows the current choice.
- Each press moves to the next choice: Auto → Light → Dark → Auto.
- Auto follows the device scheme, also while the page is open. Light and Dark ignore it.
- The change is immediate: no reload, no request to the server, form input and messages stay.
- The choice is kept in the browser: after reload, logout and login, and in new tabs. The Sign in page
  uses the same choice.
- Tabs that are already open do not update until they are reloaded.

## Reference values

| Item             | Value                                              |
|------------------|----------------------------------------------------|
| Button labels    | `Theme: Auto`, `Theme: Light`, `Theme: Dark`       |
| Light appearance | White page background, dark text                   |
| Dark appearance  | Near-black page background, light text             |
| Exact background | Light `rgb(255, 255, 255)`, Dark `rgb(22, 24, 28)` |
| Saved choice     | `localStorage` key `hotel-theme`                   |

## Common preconditions

- The app runs at `http://127.0.0.1:8765`. Use this host, not `localhost`: the login and the saved theme
  belong to one exact host.
- Logged in as admin, on `/admin/rooms`.
- No saved theme choice, unless the case says otherwise.
- Device scheme is light, unless the case says otherwise.

## Index

| ID           | Title                                             | Priority | Suite      |
|--------------|---------------------------------------------------|----------|------------|
| TC-THEME-001 | Default choice is Auto                            | High     | smoke      |
| TC-THEME-002 | Button cycles Auto → Light → Dark → Auto          | High     | smoke      |
| TC-THEME-003 | Saved choice survives a reload                    | High     | smoke      |
| TC-THEME-004 | Auto follows a device scheme change without reload | Medium  | regression |
| TC-THEME-005 | Light and Dark ignore a device scheme change      | Medium   | regression |
| TC-THEME-006 | Choice survives logout and login                  | Medium   | regression |
| TC-THEME-007 | Choice made on Sign in applies to Rooms           | High     | smoke      |
| TC-THEME-008 | Back and Forward show the current choice          | Low      | regression |
| TC-THEME-009 | New and reloaded tabs use the latest choice       | Low      | regression |
| TC-THEME-010 | Switching theme keeps form input and messages     | Medium   | regression |
| TC-THEME-011 | Button works from the keyboard                    | Medium   | regression |
| TC-THEME-012 | Focus ring is visible in both appearances         | Low      | regression |
| TC-THEME-013 | Rooms page is readable in both appearances        | Medium   | regression |
| TC-THEME-014 | Header fits a narrow screen with every label      | Low      | regression |
| TC-THEME-015 | Choice is saved in localStorage                   | Low      | regression |
| TC-THEME-016 | Invalid saved value falls back to Auto            | Low      | regression |
| TC-THEME-017 | Switcher works when storage is unavailable        | Low      | regression |
| TC-THEME-018 | Sign in page: button cycles through the themes    | High     | smoke      |
| TC-THEME-019 | Sign in page: saved choice survives a reload      | High     | smoke      |

---

## TC-THEME-001: Default choice is Auto

| Field      | Value                       |
|------------|-----------------------------|
| Priority   | High                        |
| Suite      | smoke                       |
| Source     | README (Auto behaviour); Observed (Auto is the default) |
| Automation | Not automated               |

### Preconditions

- Common preconditions, with the device scheme from the table.

### Test data

| Device scheme | Expected appearance |
|---------------|---------------------|
| light         | Light               |
| dark          | Dark                |

### Steps

| # | Action              | Expected result                                                      |
|---|---------------------|----------------------------------------------------------------------|
| 1 | Open `/admin/rooms` | The button reads `Theme: Auto`; the page has the expected appearance |

### Postconditions / cleanup

- None.

---

## TC-THEME-002: Button cycles Auto → Light → Dark → Auto

| Field      | Value            |
|------------|------------------|
| Priority   | High             |
| Suite      | smoke            |
| Source     | README           |
| Technique  | State transition |
| Automation | Partly automated by `test_theme_switcher_moves_to_the_next_theme` and `test_theme_switcher_returns_to_auto_after_dark` (`tests/ui/test_theme.py`); it runs on the public home page, not on Rooms, and checks the button text and the `data-theme` attribute, not the appearance |

### Preconditions

- Common preconditions (device scheme light).

### Steps

| # | Action                  | Expected result                    |
|---|-------------------------|------------------------------------|
| 1 | Press the theme button  | `Theme: Light`; light appearance   |
| 2 | Press it again          | `Theme: Dark`; dark appearance     |
| 3 | Press it again          | `Theme: Auto`; light appearance    |

### Postconditions / cleanup

- Clear the saved choice.

---

## TC-THEME-003: Saved choice survives a reload

| Field      | Value          |
|------------|----------------|
| Priority   | High           |
| Suite      | smoke          |
| Source     | README         |
| Technique  | Decision table |
| Automation | Partly automated by `test_chosen_theme_is_kept_after_reload` (`tests/ui/test_theme.py`); it runs on the public home page and checks the button text and the `data-theme` attribute |

### Preconditions

- Common preconditions, with the saved choice and device scheme from the table.

### Test data

| Saved choice | Device scheme | Expected appearance |
|--------------|---------------|---------------------|
| Light        | dark          | Light               |
| Dark         | light         | Dark                |
| Auto         | dark          | Dark                |
| Auto         | light         | Light               |

### Steps

| # | Action          | Expected result                                                |
|---|-----------------|----------------------------------------------------------------|
| 1 | Reload the page | The button shows the saved choice; expected appearance is used |

### Postconditions / cleanup

- Clear the saved choice.

---

## TC-THEME-004: Auto follows a device scheme change without reload

| Field      | Value         |
|------------|---------------|
| Priority   | Medium        |
| Suite      | regression    |
| Source     | README        |
| Automation | Not automated |

### Preconditions

- Common preconditions; choice is Auto, device scheme light.

### Steps

| # | Action                                      | Expected result                       |
|---|---------------------------------------------|---------------------------------------|
| 1 | Switch the device scheme to dark, no reload | Dark appearance; still `Theme: Auto`  |
| 2 | Switch the device scheme back to light      | Light appearance; still `Theme: Auto` |

### Postconditions / cleanup

- Reset the device scheme.

---

## TC-THEME-005: Light and Dark ignore a device scheme change

| Field      | Value          |
|------------|----------------|
| Priority   | Medium         |
| Suite      | regression     |
| Source     | README         |
| Technique  | Decision table |
| Automation | Not automated  |

### Preconditions

- Common preconditions, with the saved choice from the table.

### Test data

| Saved choice | Expected appearance |
|--------------|---------------------|
| Light        | Light               |
| Dark         | Dark                |

### Steps

| # | Action                                 | Expected result                    |
|---|----------------------------------------|------------------------------------|
| 1 | Switch the device scheme to dark       | Expected appearance                |
| 2 | Switch the device scheme back to light | Expected appearance                |

### Postconditions / cleanup

- Clear the saved choice; reset the device scheme.

---

## TC-THEME-006: Choice survives logout and login

| Field      | Value         |
|------------|---------------|
| Priority   | Medium        |
| Suite      | regression    |
| Source     | README        |
| Automation | Not automated |

### Preconditions

- Common preconditions; saved choice is Dark. The login session is used only by this case, because
  logging out ends it.

### Steps

| # | Action          | Expected result                                     |
|---|-----------------|-----------------------------------------------------|
| 1 | Press "Log out" | Sign in page shows `Theme: Dark`, dark appearance   |
| 2 | Sign in         | Rooms page shows `Theme: Dark`, dark appearance     |

### Postconditions / cleanup

- Clear the saved choice.

---

## TC-THEME-007: Choice made on Sign in applies to Rooms

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | smoke         |
| Source     | README        |
| Automation | Not automated |

### Preconditions

- Logged out, on `/login`, no saved choice, device scheme light.

### Steps

| # | Action                       | Expected result                                 |
|---|------------------------------|-------------------------------------------------|
| 1 | Press the theme button twice | `Theme: Dark`, dark appearance                  |
| 2 | Sign in                      | Rooms page shows `Theme: Dark`, dark appearance |

### Postconditions / cleanup

- Log out; clear the saved choice.

---

## TC-THEME-008: Back and Forward show the current choice

| Field      | Value         |
|------------|---------------|
| Priority   | Low           |
| Suite      | regression    |
| Source     | Observed      |
| Automation | Not automated |

### Preconditions

- Common preconditions; saved choice is Light.

### Steps

| # | Action                             | Expected result                         |
|---|------------------------------------|-----------------------------------------|
| 1 | Open `/login` in the same tab      | `Theme: Light`                          |
| 2 | Press the theme button             | `Theme: Dark`, dark appearance          |
| 3 | Press the browser's Back button    | Rooms page: `Theme: Dark`, dark         |
| 4 | Press the browser's Forward button | Sign in page: `Theme: Dark`, dark       |

### Postconditions / cleanup

- Clear the saved choice.

---

## TC-THEME-009: New and reloaded tabs use the latest choice

| Field      | Value         |
|------------|---------------|
| Priority   | Low           |
| Suite      | regression    |
| Source     | Observed      |
| Automation | Not automated |

### Preconditions

- Common preconditions; saved choice is Light; one tab (A) on `/admin/rooms`.

### Steps

| # | Action                             | Expected result                |
|---|------------------------------------|--------------------------------|
| 1 | Open `/admin/rooms` in tab B       | B shows `Theme: Light`         |
| 2 | In A, press the theme button       | A shows `Theme: Dark`, dark    |
| 3 | Reload tab B                       | B shows `Theme: Dark`, dark    |

### Postconditions / cleanup

- Close tab B; clear the saved choice.

---

## TC-THEME-010: Switching theme keeps form input and messages

| Field      | Value         |
|------------|---------------|
| Priority   | Medium        |
| Suite      | regression    |
| Source     | Observed      |
| Automation | Not automated |

### Preconditions

- Common preconditions.

### Test data

- A unique room number starting with `M-` (at most 10 characters); price `10`.

### Steps

| # | Action                                                              | Expected result                                  |
|---|---------------------------------------------------------------------|--------------------------------------------------|
| 1 | Add a room with the test data                                       | Message `Room <number> added`                    |
| 2 | Press the theme button                                              | The message is still shown                       |
| 3 | Type `M-keep`, select `Suite`, enter price `55`, tick "Accessible"  | The values are in the form                       |
| 4 | Press the theme button                                              | The theme changes; all four values are unchanged |

### Postconditions / cleanup

- Delete the added room; clear the saved choice.

---

## TC-THEME-011: Button works from the keyboard

| Field      | Value         |
|------------|---------------|
| Priority   | Medium        |
| Suite      | regression    |
| Source     | Observed      |
| Automation | Not automated |

### Preconditions

- Common preconditions; page freshly loaded.

### Steps

| # | Action          | Expected result                               |
|---|-----------------|-----------------------------------------------|
| 1 | Press Tab once  | Focus is on the theme button                  |
| 2 | Press Enter     | `Theme: Light`; focus stays on the button     |
| 3 | Press Space     | `Theme: Dark`; focus stays on the button      |
| 4 | Press Tab       | Focus moves to "Log out"                      |
| 5 | Press Shift+Tab | Focus returns to the theme button             |

### Postconditions / cleanup

- Clear the saved choice.

---

## TC-THEME-012: Focus ring is visible in both appearances

| Field      | Value                             |
|------------|-----------------------------------|
| Priority   | Low                               |
| Suite      | regression                        |
| Source     | Observed                          |
| Automation | Manual only (visual judgment)     |

### Preconditions

- Common preconditions; page freshly loaded.

### Steps

| # | Action                      | Expected result                                |
|---|-----------------------------|------------------------------------------------|
| 1 | Press Tab once              | A blue ring clearly marks the theme button     |
| 2 | Press Enter, then Space     | Dark appearance; the ring is still clearly seen |

### Postconditions / cleanup

- Clear the saved choice.

---

## TC-THEME-013: Rooms page is readable in both appearances

| Field      | Value                       |
|------------|-----------------------------|
| Priority   | Medium                      |
| Suite      | regression                  |
| Source     | Observed                    |
| Automation | Manual only (readability)   |

### Preconditions

- Common preconditions, with the saved choice from the table; one room created for this case.

### Test data

| Saved choice | Error text | Success text |
|--------------|------------|--------------|
| Light        | Dark red   | Dark green   |
| Dark         | Light red  | Light green  |

### Steps

| # | Action                                      | Expected result                                                                                                   |
|---|---------------------------------------------|-------------------------------------------------------------------------------------------------------------------|
| 1 | Look at the page                            | Heading, header buttons, field labels, fields, drop-down, checkbox, "Add room", table text, table borders and "Delete" are all readable |
| 2 | Add a room with the same number as yours    | `room <number> already exists` is readable, in the error colour                                                    |
| 3 | Add a room with a new unique number         | `Room <number> added` is readable, in the success colour                                                           |

### Postconditions / cleanup

- Delete both rooms; clear the saved choice.

### Notes

- The lower-case start of the error message is recorded as the app shows it.

---

## TC-THEME-014: Header fits a narrow screen with every label

| Field      | Value                          |
|------------|--------------------------------|
| Priority   | Low                            |
| Suite      | regression                     |
| Source     | Observed                       |
| Automation | Manual only (layout)           |

### Preconditions

- Common preconditions; viewport 375x700.

### Steps

| # | Action                                      | Expected result                                                                  |
|---|---------------------------------------------|----------------------------------------------------------------------------------|
| 1 | Press the theme button three times, looking at the header after each press | "Rooms", the theme button and "Log out" are fully visible and do not overlap |

### Postconditions / cleanup

- Restore the viewport; clear the saved choice.

### Notes

- This case covers the header only. The rooms table is out of scope (see Todo).

---

## TC-THEME-015: Choice is saved in localStorage

| Field      | Value         |
|------------|---------------|
| Priority   | Low           |
| Suite      | regression    |
| Source     | README (storage place); Observed (key and values) |
| Automation | Not automated |

### Preconditions

- Common preconditions.

### Steps

| # | Action                                    | Expected result                |
|---|-------------------------------------------|--------------------------------|
| 1 | Inspect `localStorage` before any press   | No `hotel-theme` key           |
| 2 | Press the theme button and inspect        | `hotel-theme` = `light`        |
| 3 | Press it again and inspect                | `hotel-theme` = `dark`         |
| 4 | Press it again and inspect                | `hotel-theme` = `auto`         |

### Postconditions / cleanup

- Clear the saved choice.

---

## TC-THEME-016: Invalid saved value falls back to Auto

| Field      | Value                    |
|------------|--------------------------|
| Priority   | Low                      |
| Suite      | regression               |
| Source     | Observed                 |
| Technique  | Equivalence partitioning |
| Automation | Not automated            |

### Preconditions

- Common preconditions; `hotel-theme` in `localStorage` set to a value from the table.

### Test data

- `purple`, empty string, `DARK`, ` dark ` (with spaces), `<b>x</b>`

### Steps

| # | Action                 | Expected result                                                      |
|---|------------------------|----------------------------------------------------------------------|
| 1 | Reload the page        | `Theme: Auto`; appearance follows the device scheme; no console error |
| 2 | Press the theme button | `Theme: Light`                                                       |

### Postconditions / cleanup

- Clear the saved choice.

---

## TC-THEME-017: Switcher works when storage is unavailable

| Field      | Value         |
|------------|---------------|
| Priority   | Low           |
| Suite      | regression    |
| Source     | Observed      |
| Automation | Not automated |

### Preconditions

- A browser where reading `window.localStorage` throws a `SecurityError` but cookies still work. This
  was simulated with a script injected before the page loads.
- Logged in, on `/admin/rooms`, device scheme light.

### Steps

| # | Action                                    | Expected result                                        |
|---|-------------------------------------------|--------------------------------------------------------|
| 1 | Press the theme button three times        | Light, Dark, Auto in turn, each with its appearance    |
| 2 | Press it twice (Dark), then reload        | `Theme: Auto`, light appearance; no console error      |

### Postconditions / cleanup

- Close that browser context.

---

## TC-THEME-018: Sign in page: button cycles through the themes

| Field      | Value            |
|------------|------------------|
| Priority   | High             |
| Suite      | smoke            |
| Source     | README (cycle); Observed (Auto is the default) |
| Technique  | State transition |
| Automation | Not automated    |

### Preconditions

- Logged out, on `/login`, no saved choice, device scheme light.

### Steps

| # | Action                    | Expected result                  |
|---|---------------------------|----------------------------------|
| 1 | Look at the theme button  | `Theme: Auto`; light appearance  |
| 2 | Press the theme button    | `Theme: Light`; light appearance |
| 3 | Press it again            | `Theme: Dark`; dark appearance   |
| 4 | Press it again            | `Theme: Auto`; light appearance  |

### Postconditions / cleanup

- Clear the saved choice.

---

## TC-THEME-019: Sign in page: saved choice survives a reload

| Field      | Value         |
|------------|---------------|
| Priority   | High          |
| Suite      | smoke         |
| Source     | README        |
| Automation | Not automated |

### Preconditions

- Logged out, on `/login`, saved choice is Dark, device scheme light.

### Steps

| # | Action          | Expected result                |
|---|-----------------|--------------------------------|
| 1 | Reload the page | `Theme: Dark`; dark appearance |

### Postconditions / cleanup

- Clear the saved choice.

---

## Suspected defects

None for the theme feature.

## Todo (out of scope)

- Firefox, Safari and real operating system scheme switching. Only Chrome was used, with an emulated
  device scheme.
- Open tabs are not kept in sync, and a press in an older tab may overwrite a newer choice. This is
  accepted behaviour for now.
- Mobile view: at 375x700 the rooms table makes the whole page scroll sideways (426 px wide), so
  "Actions" and "Delete" are partly off screen. Not caused by the theme.

## Won't do (accepted)

We are aware of these gaps and have decided not to test them.

- Accessibility (no strict requirements for now): screen reader announcement of the label change,
  forced colours and high contrast modes, and measured WCAG contrast ratios. Readability was judged
  by eye.
- Flash of the wrong theme while loading: not relevant. With Dark saved, the dark setting was already
  applied when the page body appeared (5 loads); the first painted frame was not checked visually.
