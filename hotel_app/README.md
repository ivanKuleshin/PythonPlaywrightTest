# Hotel app

The system under test for this framework: a small hotel admin app with a web UI and a REST API.
It exists so that every test case, including negative ones, can run against a local,
offline and deterministic target.

## How it works

- Staff sign in with a role (`admin` or `receptionist`). Admins manage rooms and users;
  receptionists can view and delete bookings. Guests can book and cancel rooms without signing in.
- All data lives in an in-memory store (no database). Each start is clean and data is lost on
  stop, so tests create and clean up their own data.
- The admin from the environment variables is seeded as user 1 (role admin) at startup.
- Signing in returns a token and sets a `token` cookie. Protected endpoints accept either
  the cookie or an `Authorization: Bearer <token>` header.
- A lock guards the store, so parallel test workers cannot corrupt shared data.

## Tech stack

- **Python 3.14** and **FastAPI** (served by **Uvicorn**)
- **Pydantic** models for request validation (invalid data returns 422)
- Plain HTML, CSS and vanilla JavaScript pages in `static/` that call the API with `fetch`

## Code layout

This folder is a standalone uv project: it has its own `pyproject.toml`, `uv.lock`,
`.python-version` and `.venv`, and depends on nothing outside it. Copy the folder anywhere
and it runs.

```text
hotel_app/
├── pyproject.toml           # Dependencies (fastapi, pydantic, uvicorn) and ruff settings
├── uv.lock                  # Pinned versions
├── README.md
└── src/hotel_app/
    ├── main.py              # Entry point: creates the app, latency middleware, /api/health, plugs in routers
    ├── config.py            # Settings (env variables), static folder path, room types
    ├── models.py            # Pydantic request/response models and field validation
    ├── store.py             # In-memory store and shared business checks (404/409 errors)
    ├── security.py          # current_user and require_role for the API, cookie checks for pages
    ├── routers/
    │   ├── auth.py          # /api/auth/login, /api/auth/logout, /api/auth/me
    │   ├── rooms.py         # /api/rooms
    │   ├── public.py        # /api/availability, /api/public/bookings/{reference}
    │   ├── bookings.py      # /api/bookings
    │   ├── users.py         # /api/users
    │   ├── contact.py       # /api/contact (own models and in-memory list)
    │   └── pages.py         # PAGES table (path → HTML file + access), favicon, /static files
    └── static/              # Staff pages: login, rooms, bookings, users, forbidden (.html)
                             # Public pages: home, room, confirmation, about, contact (.html)
                             # Per-page CSS: rooms, bookings, about, contact, guest (public site)
                             # Shared: layout.js (header), style.css, theme.css + theme.js (dark theme)
                             # Images: favicon.svg, hotel.svg
```

To add an endpoint, put it in the matching router (or a new one included in `main.py`);
put checks that several routes share in `store.py`.

To add a page, create its HTML file in `static/` and give it a row in `PAGES` (`routers/pages.py`)
and a nav link in `layout.js`. Planned pages are already listed in both; until their file
exists they answer 404. A page starts with `<header data-area="admin|public"><h1>…</h1></header>`
followed by `<script src="/static/layout.js"></script>`, which adds the nav and header buttons.

## Run

From this folder (`hotel_app/`):

```sh
uv sync
uv run uvicorn hotel_app.main:app --port 8765 --reload
```

From a parent folder, add `--directory hotel_app` to both `uv` commands.

Open <http://127.0.0.1:8765>. Interactive API docs are at <http://127.0.0.1:8765/docs>.

| Environment variable   | Default      | Purpose                         |
| ---------------------- | ------------ | ------------------------------- |
| `HOTEL_ADMIN_USER`     | `admin`      | Admin username                  |
| `HOTEL_ADMIN_PASSWORD` | `hotel-demo` | Admin password                  |
| `HOTEL_LATENCY_MS`     | `0`          | Extra delay for every `/api` call |

## Pages

| Path           | Description                                                                      |
| -------------- | -------------------------------------------------------------------------------- |
| `/`            | Public home page: welcome text and the "Find a room" availability search. See "Public guest site" |
| `/login`       | Sign-in form (username, password). When already signed in, redirects (307) to `/admin/rooms` (fixed target, `next` is ignored) |
| `/admin/rooms` | Rooms table and "Add room" form; logout in the header. Redirects to `/login` if not signed in. See "Rooms page" |
| `/admin/bookings` | Bookings table, "Add booking" form, room filter, Edit dialog. Staff only |
| `/admin/users` | Users table and "Add user" form. Admin only |
| `/rooms/{number}` | Public. Room details and the booking form; HTTP 404 "Room not found" page for an unknown number |
| `/booking/{reference}` | Public. Booking confirmation; HTTP 404 "Booking not found" page for an unknown reference |
| `/about`       | Public. Hotel description, image, Facilities cards, FAQ accordion, link "Contact us" |
| `/contact`     | Public. Address, phone, email and the "Send a message" form |

Every page works on phones (from 360px wide) and desktops: pages have a viewport meta tag, never scroll
sideways, and on narrow or touch screens controls are at least 44px high. Each data table sits in a
`<div class="table-scroll">` that scrolls sideways on its own; the navigation is never collapsed.

Every page has a header with the page title, a main navigation (`<nav aria-label="Main">`, the
current page's link has `aria-current="page"`) and a theme switcher (`#theme-toggle`) that cycles
**Auto → Light → Dark**. Auto follows the browser's light/dark setting; the choice is saved
in `localStorage`.

- Staff pages (`/admin/...`) show the links Home · Rooms · Bookings · Users and a "Log out" button; it signs out and opens `/login`.
- Public pages show the links Home · About · Contact · Sign-in. When the visitor is signed in
  (`/api/auth/me` answers 200; the `token` cookie is HttpOnly, so the script cannot read it), they also
  show a "Log out" button in the header actions after the theme switcher, and the
  "Sign-in" link becomes a "Rooms" link to `/admin/rooms`. Unlike on staff pages, "Log out" here does not
  leave the page: once `POST /api/auth/logout` succeeds, the header changes in place without a reload ("Log out"
  disappears, "Rooms" turns back into "Sign-in" to `/login`). If the request fails, the header stays as it is.
  Signed out, or when the check fails, the header is the signed-out one ("Sign-in", no "Log out").
- Staff pages redirect to `/login?next=<path>` when not signed in.
- Admin-only pages (`/admin/users`) answer a signed-in receptionist with HTTP 403 and an
  "Access denied" page (`<main class="forbidden">`) that links back to `/admin/rooms`.
- On staff pages the Users link is hidden until `/api/auth/me` confirms an admin, and
  `#current-user` ("Signed in as <username> (Admin|Receptionist)") is added to the header.
- Pages are sent with `Cache-Control: no-store`, so after logout the browser never shows a
  staff page from its cache. Files under `/static/` are sent with `Cache-Control: no-cache`:
  the browser checks with the server on every load, so CSS and JS changes show at once.

### Rooms page

- "Add room" form: Number, Type, Price, Accessible, Description (textarea), Max guests (number,
  default 2), Amenities (fieldset with one checkbox per amenity), Available from, Available to (date inputs, empty
  by default), "Add room" button. Messages:
  page-level `role="status"` ("Room 101 added", "Room 101 deleted", "Room 101 updated") and
  `role="alert"`, both outside any dialog.
- Table columns: Number, Type, Price, Accessible, Max guests, Amenities (comma-separated, "—" when
  none), Actions. Actions: "Edit", then "Delete". With no rooms the table shows one row "No rooms yet".
- Date filter (all staff), between the messages and the table: `<form aria-label="Filter by date">` with Check-in
  and Check-out (date inputs, empty by default), "Filter" and "Show all". "Filter" keeps the rooms that
  `GET /api/availability` returns for those dates, so the rules are the public search's (see "Business rules");
  the table keeps its order. With none left it shows one row "No rooms available for these dates". Bad or missing
  dates show the error in the page `role="alert"` and leave the table as it was. The filter stays on after adding,
  editing and deleting rooms; "Show all" or a reload removes it. The last filter action wins over a slower
  reload that started before it. The buttons stay enabled and keep the focus.
- "Delete" asks a browser confirm dialog ("Delete room <number>?"); dismissing it does nothing. After
  a delete, focus moves to the Number field of the add form; after a saved edit, to the Edit button of that row
  (to the Number field when the date filter no longer shows the room).
- "Add room" and "Save" are disabled while their request runs, so a double click sends one request.
- Validation errors read "<Field>: <message>" (for example "Price: Input should be greater than 0"), joined
  with "; ". The same format is used on the Bookings and Users pages.
- "Edit" opens a modal `<dialog>` named "Edit room" (`aria-labelledby`) prefilled with all fields, with "Save" and
  "Cancel". It is created on open and removed on close, so its labels never clash with the add
  form while it is closed. Errors show in a `role="alert"` inside the dialog. Escape or "Cancel"
  closes without saving. Save sends `PUT /api/rooms/{id}`.
- Receptionists see the table only: the add form and the Actions column are not rendered.

### Bookings page

- "Add booking" form: Room (select, placeholder "Select a room", options "Room <number> (<type>)"),
  Guest name, Check-in, Check-out (date inputs), "Add booking" button. Messages: `role="status"`
  ("Booking for Ann added", "... updated", "... cancelled"), errors: `role="alert"`.
- "Filter by room" select ("All rooms" by default) reloads the table for one room.
- Table columns: Guest, Room (number), Check-in, Check-out, Nights, Status (Booked / Cancelled),
  Actions. With no bookings the table shows one row "No bookings yet".
- "Edit" opens a dialog "Edit booking" with the same fields, "Save" and "Cancel"; API errors are
  shown inside the dialog. Escape or "Cancel" closes it without saving.
- "Cancel booking" asks a browser confirm dialog ("Cancel booking for <guest>?"); dismissing it does nothing.
  It deletes the booking.
- A booking cancelled by its guest stays in the table. Its row has only "Delete" (confirm
  "Delete booking for <guest>?", status "Booking for <guest> deleted").

### Public guest site

- Home (`/`): `<h1>Hotel Demo</h1>`, a welcome paragraph and `<form aria-label="Find a room">`:
  Check-in and Check-out (date inputs, default today and tomorrow in local time), Room type
  (select: "Any type" + the five types), Guests (number 1-6, default 2), "Search" button. One
  search runs on load. Results are `.cards` in `<section aria-label="Available rooms">`; each
  `<article data-number>` has `<h3>Room <number></h3>`, type, "$<price> / night", "Up to <n>
  guests", amenities list, an "Accessible" badge when accessible, links "Details"
  (`/rooms/<number>`) and "Book" (`/rooms/<number>?checkin=..&checkout=..#book`).
  `<p role="status">`: "<n> rooms available" ("1 room available") or "No rooms available for these
  dates"; while the request runs it shows "Searching…" and "Search" is disabled. Errors:
  `<p role="alert">`.
- Room page (`/rooms/{number}`): `<h1>Room <number></h1>`, type, price per night, max guests,
  accessible (yes/no), description, `<ul aria-label="Amenities">`. Section `id="book"`
  (`<h2>Book this room</h2>`): Guest name, Check-in, Check-out (prefilled from the query string),
  "Book now". On success it opens `/booking/<reference>`; 409/422 errors show in `role="alert"`.
  "Back to search" links to `/`. Unknown number: `<h1>Room not found</h1>`, the link, no form.
- Confirmation (`/booking/{reference}`): `<h1>Booking confirmed</h1>`, reference in
  `<strong id="reference">`, a `<dl>` with guest, room (number and type), check-in, check-out,
  nights and total "$<total>". "Copy reference" copies the reference to the clipboard and shows
  "Copied!" in a `role="status"`. "Book another room" links to `/`. Unknown reference:
  `<h1>Booking not found</h1>`.
- Cancelling on the confirmation page: "Cancel booking" is shown while the booking can be cancelled
  (see "Business rules"). It asks a browser confirm dialog ("Cancel booking <reference>?"). On success
  the heading becomes "Booking cancelled", the status shows "Your booking was cancelled" and the
  button goes away. A cancelled booking keeps that heading after a reload. A booking that is too
  late to cancel shows "Free cancellation has ended." with a "Contact us" link. Errors show in
  `role="alert"`.

### Users page

- "Add user" form: Username, Password, Role (radio group Admin / Receptionist, Receptionist
  by default), "Add user" button. Messages: `role="status"` ("User bob added", "User bob deleted"),
  errors: `role="alert"`.
- Table columns: Username, Role, Active, Actions. Active is a switch (checkbox, `role="switch"`,
  label "Active") that saves at once. "Delete" asks a browser confirm dialog first.
- On the signed-in admin's own row the switch and Delete are disabled.

### About page

- `<h1>About us</h1>`, a short hotel description (fictional "Hotel Demo"), an image with `alt`
  text, "Facilities" (`<h2>`) as four `.card` blocks with an `<h3>` each, and `<h2>FAQ</h2>`:
  five `<details><summary>` items, all closed by default. A "Contact us" link goes to `/contact`.

### Contact page

- `<h1>Contact us</h1>`, an `<address>` with the fictional address, phone and email.
- Form "Send a message" (`novalidate`, validated in JavaScript): Name, Email (`type="email"`),
  Topic (select: placeholder "Choose a topic" with an empty value, Booking, Billing, Feedback,
  Other), Message (textarea), "Send message" button.
- Inline errors under each field (linked by `aria-describedby`, the field gets
  `aria-invalid="true"`): "Name is required", "Enter a valid email address", "Choose a topic",
  "Message must be at least 10 characters". No request is sent while any error is shown.
- Server errors appear in `<p role="alert" id="error">`. On success `<p role="status"
  id="status">` shows "Thank you, <name>! We will reply within 24 hours." and the form is reset.
- Values are trimmed before validation and sending.

## Roles and permissions

| Area                          | Not signed in | receptionist | admin |
| ----------------------------- | ------------- | ------------ | ----- |
| Rooms: GET                    | yes           | yes          | yes   |
| Rooms: POST, PUT, DELETE      | 401           | 403          | yes   |
| Bookings: POST                | yes           | yes          | yes   |
| Bookings: GET, PUT, DELETE    | 401           | yes          | yes   |
| Users: all `/api/users`       | 401           | 403          | yes   |
| Contact: POST                 | yes           | yes          | yes   |
| Contact: GET list, DELETE     | 401           | 403          | yes   |

401 "authentication required": no token or an unknown/revoked token.
403 "insufficient permissions": signed in, but the role is not allowed.

## API endpoints

| Method | Path                       | Auth | Description                                          |
| ------ | -------------------------- | ---- | ---------------------------------------------------- |
| POST   | `/api/auth/login`          | –    | Sign in; returns a token and sets a cookie           |
| POST   | `/api/auth/logout`         | –    | Sign out; clears the cookie                          |
| GET    | `/api/auth/me`             | any  | The signed-in user (id, username, role, active)      |
| GET    | `/api/rooms`               | –    | List rooms                                           |
| GET    | `/api/rooms/{id}`          | –    | Get one room (404 if missing)                        |
| GET    | `/api/rooms/by-number/{number}` | – | Get one room by its number, ignoring letter case (404 "room not found") |
| GET    | `/api/availability?checkin=&checkout=&type=&guests=` | – | Rooms free for [checkin, checkout), optional type and guests filters, sorted by price then number (422 on bad input) |
| GET    | `/api/public/bookings/{reference}` | – | Booking summary: reference, guest_name, room_number, room_type, checkin, checkout, nights, total_price, status (`booked` / `cancelled`), cancellable (404 "booking not found") |
| POST   | `/api/public/bookings/{reference}/cancel` | – | Guest cancels a booking; returns the same summary (404, 409) |
| POST   | `/api/rooms`               | admin | Create a room (409 on duplicate number)              |
| PUT    | `/api/rooms/{id}`          | admin | Update a room                                        |
| DELETE | `/api/rooms/{id}`          | admin | Delete a room (409 if it has bookings)               |
| GET    | `/api/bookings?room_id=`   | staff | List bookings, optionally filtered by room           |
| POST   | `/api/bookings`            | –    | Create a booking (409 if dates overlap or are outside the room's window); the response has a `reference` |
| GET    | `/api/bookings/{id}`       | staff | Get one booking (404 if missing)                    |
| PUT    | `/api/bookings/{id}`       | staff | Replace a booking (404 booking/room, 409 if dates overlap another booking or new dates are outside the room's window) |
| DELETE | `/api/bookings/{id}`       | staff | Delete a booking                                     |
| GET    | `/api/users`               | admin | List users (never includes passwords)               |
| POST   | `/api/users`               | admin | Create a user (201; 409 on duplicate username)      |
| GET    | `/api/users/{id}`          | admin | Get one user (404 if missing)                       |
| PATCH  | `/api/users/{id}`          | admin | Change `role` and/or `active`                       |
| DELETE | `/api/users/{id}`          | admin | Delete a user (204)                                 |
| POST   | `/api/contact`             | –    | Send a contact message (201)                         |
| GET    | `/api/contact`             | admin | List contact messages sorted by id                  |
| DELETE | `/api/contact/{id}`        | admin | Delete a message (204; 404 "message not found")     |
| GET    | `/api/health`              | –    | Health check                                         |

Auth column: `staff` means admin or receptionist, `any` means any signed-in user. Missing or invalid tokens return 401; a valid token with the wrong role returns 403.

## Business rules

- Room number: unique ignoring letter case (`M-101` and `m-101` clash, 409 "room m-101 already exists"), 1–10 characters (letters, digits, `-`). It is stored as typed; a room does not clash with itself, so a case-only rename is allowed. The public page `/rooms/{number}` also ignores case.
- Room type: one of Single, Double, Twin, Family, Suite.
- Room description: optional, up to 500 characters (default empty). Max guests: integer 1-6 (default 2).
- Room amenities: optional list (default empty) of Wi-Fi, TV, Balcony, Minibar, Sea view; unknown or repeated values return 422. Returned in that fixed order.
- Price: integer from 1 to 10,000.
- Availability window: optional `available_from` and `available_to` dates (default `null`, no limit; each side can be
  set alone). A stay fits when check-in is on or after `available_from` and check-out is on or before `available_to`.
  With both set, `available_to` must be after `available_from` (422 "Available to: Value error, must be after Available
  from" on the page). A `PUT` without them clears them. Past dates are allowed. Availability search and the Rooms date
  filter leave out rooms the stay does not fit; a new booking answers 409 "room is not available for these dates".
  Editing a booking applies the rule only when its room or dates change, and changing a window does not touch
  existing bookings.
- Guest name: 2–60 characters.
- Booking reference: `HD-` + 6 uppercase letters or digits, generated on create, unique, kept when
  the booking is edited. Total price = nights × room price.
- Availability: a room is free when the stay fits its availability window and no booking overlaps [checkin, checkout); `guests` keeps rooms
  with `max_guests >= guests` (1-6); `type` must be a room type; checkout must be after checkin.
- Check-in must not be before today (the server's local date): availability search and new bookings
  answer 422 "checkin must not be in the past". Editing a booking applies the rule only when
  check-in is changed. A visitor in a time zone behind the server can have their own today rejected.
- A guest can cancel a booking when check-in is at least 2 days after today (the server's local
  date). The booking is kept with status `cancelled` and no longer blocks the room. Errors (409):
  "booking is already cancelled", "free cancellation ended 2 days before check-in". Editing a
  cancelled booking answers 409 "booking is cancelled". A room whose bookings are all cancelled can
  be deleted; those bookings are deleted with it.
- Checkout must be after checkin; overlapping bookings of one room are rejected, back-to-back stays are allowed. Editing a booking ignores its own old dates when checking overlaps.
- Username: unique, 3–30 characters (letters, digits, `.`, `_`, `-`). Password: 8–64 characters. Role: `admin` or `receptionist`.
- Login: unknown user or wrong password returns 401 "invalid username or password"; a correct password on an inactive account returns 403 "account is disabled".
- An admin cannot delete, deactivate or change the role of their own account (409 "you cannot change your own account").
- The last active admin cannot be deleted, deactivated or demoted (409 "at least one active admin is required").
- Contact message: name 2–60 characters, email matching `x@y.z` (no spaces), topic one of
  Booking, Billing, Feedback, Other, message 10–1000 characters. The response has `id`, `name`,
  `email`, `topic`, `message` and `created_at` (UTC ISO timestamp). Messages live in the
  contact router's own in-memory list.
- Deactivating or deleting a user revokes all of that user's tokens (later calls return 401).
