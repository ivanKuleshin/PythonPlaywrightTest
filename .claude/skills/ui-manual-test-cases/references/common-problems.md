# Common UI problems checklist

Go through every section that applies to the feature. Each line is: what to try → the problem to look for.

## Input and validation

- Submit with required fields empty → accepted, or no message saying which field is wrong.
- Only spaces, leading or trailing spaces → treated as a real value, or creates look-alike duplicates.
- Very long text → accepted without limit, breaks the layout, or fails silently.
- Number fields: 0, negative, decimals, huge values, `1e5` → nonsense accepted or silently changed.
- Dates: past, end before start, same day, far future → impossible ranges accepted.
- Same value twice, also with different case → duplicate created.
- Special characters and markup (`O'Brien`, `<b>x</b>`, emoji, non-Latin) → rendered as HTML, mangled or rejected without reason.
- Invalid submit → other fields lose what the user typed.
- Fix the error and resubmit → the old error message stays.

## Actions and feedback

- Any action → no visible confirmation, or success shown when nothing happened.
- Double click or repeated Enter on submit → the action runs twice.
- Delete or other destructive action → no confirmation; cancelling still performs it.
- Create, edit, delete → the list shows stale data until reload.
- Edit, then cancel → changes applied anyway.
- Error messages → technical text (`[object Object]`, stack trace, raw status code).

## Lists and tables

- No items → blank area with no explanation.
- Many items → no paging or scrolling, header and rows misaligned.
- Order → changes after reload or edit; numbers sorted as text.
- Values → format differs between form and table (decimals, dates, yes/no).

## State and navigation

- Reload → chosen settings or entered data lost unexpectedly.
- Browser Back and Forward → stale page, or a form resubmitted.
- Two tabs → acting on an item already changed or deleted in the other one gives no clear error.
- Direct or unknown URL → blank page or raw error.

## Access and session

- Open a protected page logged out → content visible, even briefly.
- Log out, then Back → protected content still shown.
- Clear the session cookie, then act → silent failure instead of a redirect to login.
- Log in after a redirect → not returned to the requested page; `next=` accepts another site.
- Wrong credentials → message reveals whether the user exists.

## Accessibility and keyboard

- Tab through the page → a control is unreachable, the order is odd, or focus is invisible.
- Enter and Space → form or button does not respond.
- Fields and icon buttons → no accessible name in the snapshot.
- After an action or dialog → focus is lost.

## Layout and environment

- Narrow viewport (about 375 px) → overlap, cut-off controls, horizontal scroll.
- Dark color scheme → unreadable text or controls.

## Robustness

- Corrupted stored value (storage, cookie) → page breaks.
- Console and network after the actions → errors or failed requests the user never learns about.
