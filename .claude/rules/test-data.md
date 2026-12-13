---
paths:
  - "src/data/**/*.py"
---

# Test data factories

- Factories return models from `src/api/models/models.py` with valid defaults, and accept keyword overrides: `a_room(price=1)`, `a_booking(room_id=..., checkin=...)`.
- Every value that must be unique (room number) is generated per call, for example `"R-" + uuid4().hex[:8]`. Stay inside the spec limits: room number 1–10 characters of letters, digits and `-`; guest name 2–60 characters.
- Never use module-level counters, `random` with a fixed seed, or timestamps for uniqueness: they repeat across xdist workers.
- Keep spec constants (room types, price range, name lengths) copied in `src/data/`, never imported from `hotel_app`.
- Boundary and invalid values for negative tests are named constants or factory helpers (`MAX_PRICE`, `too_long_room_number()`), not literals scattered in tests.
- Factories only build data. Creating it in the app and cleaning it up is the job of fixtures.
