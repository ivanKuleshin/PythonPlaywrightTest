# About page: manual test cases

Derived from black-box exploration of the running app through the UI (2026-12-25).

Environment: app commit `1655755`, Chromium 159, viewport 1280x720, light color scheme.

## What the feature does (observed)

- `/about` is a public, static page: a hotel description, a picture, four "Facilities" cards, five FAQ
  questions and a "Contact us" link.
- All answers are closed when the page opens. Each question opens and closes on its own, so several can
  be open at once.
- Which answers are open is not kept: after reload or browser Back they are all closed again.
- The page has no form and saves nothing.

## Reference values

| Item | Value |
|---|---|
| Page title | `Hotel app - About` |
| Heading | `About us` |
| Intro text | `Hotel Demo is a small, friendly hotel in the middle of a fictional city. We have welcomed guests since 1998 and offer simple, clean rooms with a warm welcome.` |
| Picture description (alt) | `Illustration of the Hotel Demo building: a brown three-storey house with lit windows` |

## Common preconditions

- The app runs at `http://127.0.0.1:8765`.
- Not signed in, no cookies, empty `localStorage`, light color scheme, window 1280x720.

## Index

| ID | Title | Priority | Suite |
|---|---|---|---|
| TC-ABOUT-001 | Page shows the heading and description | High | smoke |
| TC-ABOUT-002 | Hotel picture is shown with a description | Low | regression |
| TC-ABOUT-003 | Facilities shows four cards | Medium | regression |
| TC-ABOUT-004 | All FAQ answers are closed by default | Medium | regression |
| TC-ABOUT-005 | Each question shows its answer | High | smoke |
| TC-ABOUT-006 | Several answers can be open at once | Low | regression |
| TC-ABOUT-007 | A second click closes the answer | Medium | regression |
| TC-ABOUT-008 | FAQ works from the keyboard | Medium | regression |
| TC-ABOUT-009 | Reload and Back close all answers | Low | regression |
| TC-ABOUT-010 | "Contact us" opens the Contact page | High | smoke |
| TC-ABOUT-011 | Header links work from About | Medium | regression |
| TC-ABOUT-012 | Log out keeps the page and the open answer | Low | regression |
| TC-ABOUT-013 | Page stays usable when the sign-in check fails | Low | regression |
| TC-ABOUT-014 | Page is readable in the dark theme | Low | regression |
| TC-ABOUT-015 | Page fits a narrow screen | Medium | regression |

---

## TC-ABOUT-001: Page shows the heading and description

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README (heading, description); Observed (exact texts) |
| Automation | Not automated (tests only check the heading) |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about` | Page title, heading and intro text match the reference values. |
| 2 | Look at the header | Links Home, About, Contact, Sign-in; "About" is marked as the current page; button "Theme: Auto"; no "Log out". |

---

## TC-ABOUT-002: Hotel picture is shown with a description

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | README (image with alt text); Observed (text) |
| Automation | Not automated |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about` | A picture of a building is shown (not a broken image) under the intro text. |
| 2 | Inspect the picture's accessible name | It matches the alt text in the reference values. |

---

## TC-ABOUT-003: Facilities shows four cards

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README (four cards); Observed (texts) |
| Automation | Not automated |

### Preconditions

- Common preconditions.

### Test data

| Card title | Card text |
|---|---|
| Restaurant | Local dishes served from 12:00 to 22:00. |
| Wi-Fi | Free high-speed internet in every room. |
| Fitness room | Open every day from 06:00 to 23:00. |
| Parking | Secure parking behind the building. |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about` and look under "Facilities" | Exactly four cards, in the order and with the texts from the table. |

---

## TC-ABOUT-004: All FAQ answers are closed by default

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README |
| Automation | Automated (`tests/ui/about_page/test_about_faq.py::test_faq_answers_are_closed_by_default`) |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about` and look under "FAQ" | Five questions, no answer is visible. |

---

## TC-ABOUT-005: Each question shows its answer

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README (accordion); Observed (texts) |
| Automation | Partly automated: `test_clicking_a_question_opens_only_its_answer` checks one question opens, not the answer texts |

### Preconditions

- Common preconditions.

### Test data

| Question | Answer |
|---|---|
| What are the check-in and check-out times? | Check-in starts at 14:00 and check-out is until 11:00. |
| Is parking available? | Yes, parking is free for guests and subject to availability. |
| Are pets allowed? | Small pets are welcome in Double rooms for a fee of $10 per night. |
| What is the cancellation policy? | You can cancel for free on your booking confirmation page until 2 days before check-in. |
| Is breakfast included? | Breakfast is served from 07:00 to 10:30 and is included in every rate. |

### Steps

Repeat for each row, on a freshly opened page.

| # | Action | Expected result |
|---|---|---|
| 1 | Click the question | Its answer from the table appears below it. The other four stay closed. |

---

## TC-ABOUT-006: Several answers can be open at once

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | Observed |
| Automation | Not automated |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about`, click "Is parking available?" | Its answer is shown. |
| 2 | Click "Are pets allowed?" | Both answers are shown. |

---

## TC-ABOUT-007: A second click closes the answer

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README (accordion); Observed |
| Automation | Automated (`tests/ui/about_page/test_about_faq.py::test_clicking_an_open_question_closes_its_answer`) |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about`, click "Is parking available?" | Its answer is shown. |
| 2 | Click it again | The answer is hidden. |

---

## TC-ABOUT-008: FAQ works from the keyboard

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Judgment (accessibility); Observed |
| Automation | Not automated |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about`, press Tab repeatedly | Order: Home, About, Contact, Sign-in, theme button, the five questions, "Contact us". |
| 2 | Move focus back to the first question | A visible outline surrounds it. |
| 3 | Press Enter | Its answer is shown; focus stays on the question. |
| 4 | Press Space | The answer is hidden. |

### Notes

- In WebKit on macOS, Tab behavior depends on keyboard settings. Not checked.

---

## TC-ABOUT-009: Reload and Back close all answers

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | Observed |
| Automation | Not automated |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about`, open any question, reload | All answers are closed. |
| 2 | Open any question, click "Contact us", then browser Back | The About page is shown with all answers closed. |

---

## TC-ABOUT-010: "Contact us" opens the Contact page

| Field | Value |
|---|---|
| Priority | High |
| Suite | smoke |
| Source | README |
| Automation | Automated (`tests/ui/about_page/test_about_faq.py::test_contact_us_link_opens_the_contact_page`) |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about`, click "Contact us" under the FAQ | URL is `/contact`, heading "Contact us". |

---

## TC-ABOUT-011: Header links work from About

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | README (public header); Observed |
| Automation | Not automated |

### Preconditions

- Common preconditions.

### Test data

| Link | URL | Page heading |
|---|---|---|
| Home | `/` | Hotel Demo |
| Contact | `/contact` | Contact us |
| Sign-in | `/login` | Hotel app |
| About | `/about` | About us |

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about`, click the link in the header | The URL and heading from the table. |

---

## TC-ABOUT-012: Log out keeps the page and the open answer

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | README (header changes without a reload) |
| Automation | Partly automated: the header part is in `tests/ui/test_info_pages.py`; the open answer is not checked |

### Preconditions

- Signed in as the admin.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about` | Header shows Home, About, Contact, Rooms and "Log out". |
| 2 | Click "What are the check-in and check-out times?" | Its answer is shown. |
| 3 | Click "Log out" | URL stays `/about`; the header shows "Sign-in" and no "Log out"; the answer is still shown. |

---

## TC-ABOUT-013: Page stays usable when the sign-in check fails

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | README |
| Automation | Automated: `test_page_is_usable_when_the_sign_in_check_fails` (`tests/ui/about_page/test_about_faq.py`) |

### Preconditions

- Common preconditions.
- The request `/api/auth/me` is blocked (DevTools request blocking).

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about` | The signed-out header ("Sign-in", no "Log out") and the five FAQ questions are shown. |

---

## TC-ABOUT-014: Page is readable in the dark theme

| Field | Value |
|---|---|
| Priority | Low |
| Suite | regression |
| Source | Observed |
| Automation | Manual only (readability) |

### Preconditions

- Common preconditions.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Open `/about`, press the theme button until it says "Theme: Dark" | Near-black background, light text. |
| 2 | Open one question and look over the page | Text, card borders, question borders and the "Contact us" link are all readable. |

### Postconditions / cleanup

- Clear `localStorage`.

---

## TC-ABOUT-015: Page fits a narrow screen

| Field | Value |
|---|---|
| Priority | Medium |
| Suite | regression |
| Source | Judgment; Observed |
| Automation | Manual only (layout) |

### Preconditions

- Common preconditions.

### Test data

- Window widths: 375 and 320 px.

### Steps

| # | Action | Expected result |
|---|---|---|
| 1 | Set the width, open `/about` | No horizontal scroll; the header wraps; cards are in one column; the picture fits the width. |
| 2 | Open all five questions | Questions and answers wrap inside their boxes, nothing overlaps. |

---

## Suspected defects

### Unknown address shows raw JSON

- **Severity:** Low (affects the whole app, not only About)
- **Steps to reproduce:** 1. Open `/About` (capital A) or `/about/xyz`.
- **Expected:** a normal "Page not found" page with a way back (judgment).
- **Actual:** the page shows only `{"detail":"Not Found"}`.
- **Evidence:** HTTP 404.
- **Related case:** none.

## Not covered / open questions

- Cancelling a booking is covered in `booking-cancel-TC.md`.
- The Restaurant card says dishes are served from 12:00, while breakfast is from 07:00 to 10:30. Is
  breakfast served elsewhere?
- The facts in the texts (times, pet fee, parking) are not in the README, so the cases only record
  what the page says today.
- The theme switcher itself is covered in `theme-TC.md`; the signed-in header in `login-TC.md`
  (TC-LOGIN-015).
- WebKit and other browsers were not checked.
- A console error for `/api/auth/me` (401) appears for every signed-out visitor. It is the normal
  sign-in check.
