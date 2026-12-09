# Hotel app

The system under test for this framework: a small hotel admin app with a web UI and a REST API.
It exists so that every test case, including negative ones, can run against a local,
offline and deterministic target.

## How it works

- An admin signs in and manages rooms (add, list, delete). Guests can book rooms through the API.
- All data lives in an in-memory store (no database). Each start is clean and data is lost on
  stop, so tests create and clean up their own data.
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
    ├── security.py          # Token checks: require_auth for the API, cookie check for pages
    ├── routers/
    │   ├── auth.py          # /api/auth/login, /api/auth/logout
    │   ├── rooms.py         # /api/rooms
    │   ├── bookings.py      # /api/bookings
    │   └── pages.py         # PAGES table (path → HTML file + access), favicon, /static files
    └── static/              # Pages (login.html, rooms.html), layout.js (shared header), style.css,
                             # theme.css + theme.js (dark theme), favicon.svg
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
| `/`            | Redirects to `/admin/rooms`                                                      |
| `/login`       | Sign-in form (username, password)                                                |
| `/admin/rooms` | Rooms table and "Add room" form; logout in the header. Redirects to `/login` if not signed in |

Every page has a header with the page title, a main navigation (`<nav aria-label="Main">`, the
current page's link has `aria-current="page"`) and a theme switcher (`#theme-toggle`) that cycles
**Auto → Light → Dark**. Auto follows the browser's light/dark setting; the choice is saved
in `localStorage`.

- Staff pages (`/admin/...`) show the links Rooms · Bookings · Users and a "Log out" button.
- Public pages show the links Home · About · Contact · Staff sign in.
- Staff pages redirect to `/login?next=<path>` when not signed in.

## API endpoints

| Method | Path                       | Auth | Description                                          |
| ------ | -------------------------- | ---- | ---------------------------------------------------- |
| POST   | `/api/auth/login`          | –    | Sign in; returns a token and sets a cookie           |
| POST   | `/api/auth/logout`         | –    | Sign out; clears the cookie                          |
| GET    | `/api/rooms`               | –    | List rooms                                           |
| GET    | `/api/rooms/{id}`          | –    | Get one room (404 if missing)                        |
| POST   | `/api/rooms`               | yes  | Create a room (409 on duplicate number)              |
| PUT    | `/api/rooms/{id}`          | yes  | Update a room                                        |
| DELETE | `/api/rooms/{id}`          | yes  | Delete a room (409 if it has bookings)               |
| GET    | `/api/bookings?room_id=`   | yes  | List bookings, optionally filtered by room           |
| POST   | `/api/bookings`            | –    | Create a booking (409 if dates overlap)              |
| DELETE | `/api/bookings/{id}`       | yes  | Delete a booking                                     |
| GET    | `/api/health`              | –    | Health check                                         |

Missing or invalid tokens return 401.

## Business rules

- Room number: unique, 1–10 characters (letters, digits, `-`).
- Room type: one of Single, Double, Twin, Family, Suite.
- Price: integer from 1 to 10,000.
- Guest name: 2–60 characters.
- Checkout must be after checkin; overlapping bookings of one room are rejected, back-to-back stays are allowed.
