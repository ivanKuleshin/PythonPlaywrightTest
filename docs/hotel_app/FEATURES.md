# Hotel app feature plan

New features for the Hotel app, added to give the framework more UI elements and flows to test.
Build them in order. For each one, update `hotel_app/README.md` (the spec) first, then the app,
then the page objects and tests.

## F1 · Users and roles (API)

- [x] Roles: `admin`, `receptionist`. The env-variable admin is seeded as the first user.
- [x] Tokens belong to a user; `GET /api/auth/me` returns username and role.
- [x] 401 = not signed in, 403 = signed in but the role is not allowed.
- [x] `/api/users` (admin only): list, create, update role/active, delete.
- [x] Rules: unique username; inactive users cannot sign in; no self-delete or self-deactivate;
      the last admin cannot be removed.

## F2 · Navigation and layout

- [x] Header nav: Home · Rooms · Bookings · Users, active link marked with `aria-current`. "Home" opens the public home page, from where the other public pages are linked.
- [x] "Signed in as *name* (Role)" next to the theme toggle and logout.
- [x] Links filtered by role; opening a forbidden page directly shows a 403 page.

## F3 · Users page (`/admin/users`, admin)

- [x] Users table (username, role, status).
- [x] Add user form: username, password, role as radio buttons.
- [x] Active toggle per row; Delete with a native `confirm()`.

## F4 · Bookings page (`/admin/bookings`, admin + receptionist)

- [x] Bookings table: guest, room, dates, nights.
- [x] Filter by room (dropdown filled from the API).
- [x] Add booking form: room select, guest name, check-in/check-out date inputs.
- [x] Cancel booking with a native `confirm()`.

## F5 · Edit bookings and rooms

- [x] `PUT /api/bookings/{id}`; the overlap check ignores the booking being edited.
- [x] Edit modal (`<dialog>`) for bookings and for rooms.
- [x] Rooms permissions: receptionist can view; only admin adds, edits, deletes (buttons hidden).

## F6 · Richer room details

- [x] New room fields: description, max guests, amenities (multi-checkbox: Wi-Fi, TV, Balcony, ...).
- [x] Shown in admin forms.
- [x] Shown on the public pages (with F7).

## F7 · Public guest site (no login)

- [x] `/` becomes a public home page (it now redirects to `/admin/rooms`; check tests that rely on that).
- [x] Availability search: dates + room type, results as cards with "Details" and "Book".
- [x] Room details page `/rooms/{number}`.
- [x] Booking form, then a confirmation page with a booking reference.
- [x] "Sign-in" link to `/login`; signed in, it becomes a "Rooms" link and `/login` redirects to `/admin/rooms`.
- [x] On a public page "Log out" keeps the page: the header returns to "Sign-in" without a reload (on staff pages it opens `/login`).

## F8 · About and Contact pages (public)

- [x] About page: static hotel info (text, images, an FAQ accordion).
- [x] Contact page: contact form (name, email, topic dropdown, message) with validation
      and a success message; `POST /api/contact` stores messages in memory.
- [x] Linked from the public header (no footer yet).
