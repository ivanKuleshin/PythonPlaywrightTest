---
name: ui-manual-test-cases
description: Write manual UI test cases in Markdown (docs/test_cases/) by exploring the running app black-box through the Playwright MCP. Use this when the user wants manual or Markdown test cases or test scenarios for a feature, page or user flow, wants them updated, or asks to explore a feature through the UI and write up the findings. Not for automated pytest tests, API endpoint testing, or a quick question about how something behaves.
---

# UI manual test cases from black-box exploration

Learn what a feature does by using it in a real browser, then write test cases that a person (or a later
automation task) can follow without knowing how the app is built.

## Black-box rule

Knowledge about the application comes from two places only: `hotel_app/README.md` (the spec) and what the
browser shows while you use the app.

- Do not open anything else under `hotel_app/`: no code, templates, static files or tests.
- Do not get the code indirectly: no reading page scripts or stylesheets through `browser_evaluate`,
  network bodies of `.js`/`.css` files, or server logs.
- Allowed, because a tester can see it in browser DevTools: the accessibility tree, DOM attributes,
  computed styles, `localStorage`, `sessionStorage`, cookies, the URL, console messages, and the status
  codes and bodies of API requests.

The reason: test cases written from the code repeat what the code does, bugs included.

## 1. Prepare

1. Settle the scope: which feature, page or flow. If the request names one, don't ask.
2. Read the part of `hotel_app/README.md` that covers the scope.
3. Start the app with the `run-hotel-app` skill. Note whether it was already running.
4. Load the Playwright MCP tools in one `ToolSearch` call: `browser_navigate`, `browser_navigate_back`,
   `browser_snapshot`, `browser_click`, `browser_type`, `browser_fill_form`, `browser_select_option`,
   `browser_press_key`, `browser_wait_for`, `browser_evaluate`, `browser_run_code_unsafe`,
   `browser_emulate_media`, `browser_resize`, `browser_handle_dialog`, `browser_tabs`,
   `browser_console_messages`, `browser_network_requests`, `browser_take_screenshot`, `browser_close`
   (all prefixed `mcp__plugin_playwright_playwright__`).
5. Start from a clean state. The MCP browser profile may keep cookies and storage from earlier sessions.
   - Cookies, including HttpOnly ones that page scripts can't touch: `browser_run_code_unsafe` with
     `async (page) => { await page.context().clearCookies(); }`
   - Storage: open the app, run `localStorage.clear(); sessionStorage.clear()`, then reload.

## 2. Explore

Take a snapshot of each page involved and find the feature's controls by role and accessible name.

Write one small state probe for `browser_evaluate` that returns what this feature can change (for
example control labels and states, messages, row counts, relevant attributes, URL, storage). Run it
**before** the first action and **after every** action. Comparing the two is what turns "I clicked it"
into an expected result.

Target elements by role and name (`getByRole('button', { name: '...' })`). Snapshot refs go stale as
soon as the page re-renders or a label changes.

Explore in two passes:

1. **The feature itself:** first visit with clean storage, then every option, transition and flow.
2. **Common problems:** try every item of [`references/common-problems.md`](references/common-problems.md)
   that applies. Skip the rest on purpose.

Stop when the applicable checklist items and your own edge cases are tried and new actions show no new
behaviour.

Give records you create a unique, recognisable value (for example a room number starting with `M-`), so
they can't collide with other tests and are easy to delete. Write down actual values as you see them:
exact message texts, labels, URLs. Check visual claims (layout, readability, focus ring) with a
screenshot, with a file name under `.playwright-mcp/` (git-ignored).

### What counts as expected

The first of these that covers the behaviour:

1. A requirement from the user.
2. `hotel_app/README.md`.
3. The observed behaviour.

Report every difference between 1 or 2 and what you observe as a suspected defect. Apply your own
judgment throughout, as an experienced tester would:

- Look for bugs and usability problems: a silent failure, a misleading message, lost input, accepted
  nonsense values, inconsistency between pages, console errors.
- Think of edge cases specific to this feature, prompted by what you saw while exploring, and try them.
  The checklist is a starting point, not the limit.
- Observed behaviour you judge wrong does not become an expected result. Record it as a suspected
  defect and let the user decide.

## 3. Write and verify the test cases

Keep the browser and your test data until this step is done.

- File: `docs/test_cases/<feature>-TC.md`, with `<feature>` in lowercase and hyphens
  (`room-booking-TC.md`). If it exists, update it and keep existing IDs.
- IDs: `TC-<AREA>-<NNN>`, for example `TC-BOOKING-001`. Never reuse an ID: mark a removed case `Retired`
  in the index.
- Structure: follow [`assets/test-case-file-template.md`](assets/test-case-file-template.md).
- [`references/test-design-techniques.md`](references/test-design-techniques.md) lists techniques for
  choosing cases; pick what suits the request.

What makes a case good:

- One behaviour per case, and it runs on its own: preconditions state everything it needs, and it never
  relies on an earlier case having run.
- Steps are user actions; each has an observable expected result with exact texts and values. "Works
  correctly" is not a result.
- Prefer what a user sees over internals (storage keys, attributes). Keep internal checks to the few
  cases that are about them.
- `Source` says where the expected results come from, so a reader knows which ones only record what the
  app does today.
- Priority is user impact × likelihood of breaking. `smoke` is the handful that shows the feature is
  alive, the rest is `regression`.

Cases may be automated later, so:

- Preconditions name the state needed ("logged in, one room exists"), not the clicks to get there, so
  automation can set it up through the API.
- Check only the records the case created, never totals such as row counts: the app is shared.
- Variations that differ only in data are one case with a data table.
- Mark checks that need human eyes (readability, layout) `Manual only (<reason>)` in `Automation`.
- Keep steps in user language, without selectors or code, and still write cases that are hard to automate.

**Check every expected result against what you did and saw.** Reasonable guesses are the easiest mistake
to make while writing: "switching back restores it", "the focus ring is visible". Go back to the browser
and check. If it can't be checked, mark the step `(not verified)` or move it to "Not covered".

Finally, check that the index matches the cases.

## 4. Clean up

- Delete data you created. The app is shared, so leftovers break other people's tests.
- Clear cookies and storage, then close the browser with `browser_close`.
- Stop the app only if you started it.

## 5. Report

Tell the user briefly: where the file is, how the feature behaves, suspected defects, and what was not
covered or not verified. Leave the files uncommitted unless asked.
