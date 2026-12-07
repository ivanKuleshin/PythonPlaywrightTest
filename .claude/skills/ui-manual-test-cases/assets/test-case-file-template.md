# <Feature>: manual test cases

Derived from black-box exploration of the running app through the UI (<YYYY-MM-DD>).

Environment: app commit `<git rev-parse --short HEAD>`, <browser>, viewport <WxH>, <light/dark> color scheme.

## What the feature does (observed)

- <behaviour, as a user sees it>

## Reference values

<messages, labels, limits or colors used by several cases; delete the section if none>

## Common preconditions

- <app URL, login, clean browser state>

## Index

| ID            | Title   | Priority | Suite      |
|---------------|---------|----------|------------|
| TC-<AREA>-001 | <title> | High     | smoke      |

---

<!-- Per-case part: repeat for every case. -->

## TC-<AREA>-<NNN>: <Short title: what is verified>

| Field      | Value                                             |
|------------|---------------------------------------------------|
| Priority   | High / Medium / Low                               |
| Suite      | smoke / regression                                |
| Source     | Requirement: <which> / README / Observed          |
| Technique  | <optional; delete the row if not useful>          |
| Automation | Not automated / Planned / Automated (`tests/...`) / Manual only (<reason>) |

### Preconditions

- <state needed before step 1>

### Test data

- <values used; delete the section if none>

### Steps

| # | Action        | Expected result      |
|---|---------------|----------------------|
| 1 | <user action> | <observable outcome> |

### Postconditions / cleanup

- <what to reset, or "none">

### Notes

- <observations; delete if none>

---

## Suspected defects

<!-- Write "None found." if there are none. Repeat the block for each defect. -->

### <Short title>

- **Severity:** High / Medium / Low
- **Steps to reproduce:** <numbered steps>
- **Expected:** <result, and why: requirement, README or judgment>
- **Actual:** <what happened>
- **Evidence:** <screenshot path, console line or request status>
- **Related case:** <TC ID, or "none">

## Not covered / open questions

- <skipped areas, unverified behaviour, questions for the user>
