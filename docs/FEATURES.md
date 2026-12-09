# Hotel app feature plan

New features for the Hotel app, added to give the framework more UI elements and flows to test.
Build them in order. For each one, update `hotel_app/README.md` (the spec) first, then the app,
then the page objects and tests.

## F1 · Users and roles (API)

- [ ] Roles: `admin`, `receptionist`. The env-variable admin is seeded as the first user.
- [ ] Tokens belong to a user; `GET /api/auth/me` returns username and role.
- [ ] 401 = not signed in, 403 = signed in but the role is not allowed.
- [ ] `/api/users` (admin only): list, create, update role/active, delete.
- [ ] Rules: unique username; inactive users cannot sign in; no self-delete or self-deactivate;
      the last admin cannot be removed.

## F2 · Navigation and layout

- [ ] Header nav: Rooms · Bookings · Users, active link marked with `aria-current`.
- [ ] "Signed in as *name* (Role)" next to the theme toggle and logout.
- [ ] Links filtered by role; opening a forbidden page directly shows a 403 page.

## F3 · Users page (`/admin/users`, admin)

- [ ] Users table (username, role, status).
- [ ] Add user form: username, password, role as radio buttons.
- [ ] Active toggle per row; Delete with a native `confirm()`.

## F4 · Bookings page (`/admin/bookings`, admin + receptionist)

- [ ] Bookings table: guest, room, dates, nights.
- [ ] Filter by room (dropdown filled from the API).
- [ ] Add booking form: room select, guest name, check-in/check-out date inputs.
- [ ] Cancel booking with a native `confirm()`.

## F5 · Edit bookings and rooms

- [ ] `PUT /api/bookings/{id}`; the overlap check ignores the booking being edited.
- [ ] Edit modal (`<dialog>`) for bookings and for rooms.
- [ ] Rooms permissions: receptionist can view; only admin adds, edits, deletes (buttons hidden).

## F6 · Richer room details

- [ ] New room fields: description, max guests, amenities (multi-checkbox: Wi-Fi, TV, Balcony, ...).
- [ ] Shown in admin forms and on the public pages.

## F7 · Public guest site (no login)

- [ ] `/` becomes a public home page (it now redirects to `/admin/rooms`; check tests that rely on that).
- [ ] Availability search: dates + room type, results as cards with "Details" and "Book".
- [ ] Room details page `/rooms/{number}`.
- [ ] Booking form, then a confirmation page with a booking reference.
- [ ] "Staff sign in" link to `/login`.

## F8 · About and Contact pages (public)

- [ ] About page: static hotel info (text, images, an FAQ accordion).
- [ ] Contact page: contact form (name, email, topic dropdown, message) with validation
      and a success message; `POST /api/contact` stores messages in memory.
- [ ] Linked from the public header and footer.
