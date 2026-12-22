---
paths:
  - "src/data_builders/**/*.py"
---

# Test data builders

**Approach:** a model describes a shape (no logic); a builder makes instances of it. API models live in `src/api/models/`, UI models in `src/pages/models/`, builders in `src/data_builders/`. Tests, fixtures and API code (`src/api/`) may use builders; models never know about builders.

- One fluent builder class per entity, in `src/data_builders/<entity>_builder.py`: `RoomBuilder`, `BookingBuilder`, `UserBuilder`. A new builder already holds valid defaults; `with_*` methods change one value and return the builder, so calls chain.
- `build()` returns the request model for the intended API action, such as `CreateUserRequest` from `src/api/models/requests/`; `RoomBuilder` names this method `build_request()`. `UserBuilder` also has `build_update()`, the body of the user update. `RoomBuilder` also has `build_form()`, which returns the UI model `RoomForm` from `src/pages/models/`, and `RoomBuilder.from_room(room)` to describe a room that already exists.
- `build_room_row(form, read_only=False)` builds an expected `RoomRowModel` for table assertions. Pass `read_only=True` for the receptionist's table without an Actions column.

  ```python
  room: CreateRoomRequest = RoomBuilder().with_price(250).build_request()
  form: RoomForm = RoomBuilder.from_room(api_room).with_number(variant).build_form()
  ```

- Builders make valid data only. For a wrong value typed in the UI (an empty price), change the built form with `dataclasses.replace(RoomBuilder().build_form(), price="")`.
- Every value that must be unique (room number, guest name, username) is generated once per builder, for example `"R-" + uuid4().hex[:8]`, so `build_request()` and `build_form()` of one builder describe the same room. Stay inside the spec limits: room number 1–10 characters of letters, digits and `-`; guest name 2–60 characters.
- Never use module-level counters, `random` with a fixed seed, or timestamps for uniqueness: they repeat across xdist workers.
- Keep spec limits copied from `hotel_app/README.md` in `src/data_builders/` (`room_constants.py`), never imported from `hotel_app`. Boundary and invalid values for negative tests are named constants there too (`MAX_PRICE`, `TOO_LONG_ROOM_NUMBER`), not literals scattered in tests.
- Dependency direction: `src/data_builders/` may import `src/api/models/` and `src/pages/models/`. `src/api/` may import `src/data_builders/`; `src/pages/` and `src/assertions/` never do.
- Builders only build data. Creating it in the app and cleaning it up is the job of the steps (`src/api/steps/`) and their fixtures.
