# Hotel app pages and manual test coverage

**Yes** means manual test cases cover the main page workflows. **Partial** means
only some main workflows have cases. Neither status means every scenario is
covered or that the cases passed. Automated test coverage is separate.

| Page | Main features | Manual TC coverage |
|---|---|---|
| Home `/` | Search availability, filter by dates, room type and guests, view room cards | **Yes** — [23 cases](home-TC.md) |
| Room details `/rooms/{number}` | View room details, book a room, validate booking details | **Yes** — [17 cases](room-details-TC.md) |
| Booking confirmation `/booking/{reference}` | View booking, copy reference, cancel booking, return to search | **Yes** — [6 confirmation cases](booking-confirmation-TC.md) and [14 cancellation cases](booking-cancel-TC.md) |
| About `/about` | Hotel information, facilities, FAQ, contact link | **Yes** — [15 cases](about-TC.md) |
| Contact `/contact` | Contact details, send a message, form validation | **Yes** — [14 active cases](contact-TC.md) |
| Sign in `/login` | Sign in, sign out, session and role access | **Yes** — [27 cases](login-TC.md) |
| Rooms `/admin/rooms` | Add, edit and delete rooms; room validation; date filter and availability dates; staff permissions | **Yes** — [35 active cases](rooms-TC.md) |
| Bookings `/admin/bookings` | View, add, edit, filter and cancel/delete bookings | **Yes** — [21 staff booking cases](bookings-TC.md) and [guest cancellation cases](booking-cancel-TC.md) |
| Users `/admin/users` | Add users, activate/deactivate, delete, role access | **Yes** — [15 cases](users-TC.md) |
| Shared header and theme | Navigation, logout, Auto/Light/Dark themes | **Yes** — [theme](theme-TC.md) and [login](login-TC.md) cases |

The individual files list remaining coverage gaps, open questions and cases
that were retired.
