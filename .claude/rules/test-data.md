---
paths:
  - "src/data_builders/**/*.py"
  - "src/constants/**/*.py"
---

# Test data builders

**Folders** in `src/data_builders/`: `api/` (API builders and `BaseApiBuilder`), `ui/` (UI builders and `BaseUiBuilder`) and `base/` (`base_builder.py`: `BaseBuilder` and the unique values that builders share). Constants are in `src/constants/`.

**Approach:** a model describes a shape (no logic); a builder makes instances of it. API models live in `src/api/models/`, UI models in `src/pages/models/`, builders in `src/data_builders/`. Tests, fixtures and API code (`src/api/`) may use builders; models never know about builders.

- One fluent builder class per entity and per target, so API and UI builders are separate. The suffix names what it builds: `Api` for a request body, `Ui` for form values.

  | Builder (module) | `build()` returns |
  | --- | --- |
  | `RoomBuilderApi` (`api/room_builder_api.py`) | `CreateRoomRequest` |
  | `RoomBuilderUi` (`ui/room_builder_ui.py`) | `RoomForm` |
  | `BookingBuilderApi(room_id)` (`api/booking_builder_api.py`) | `CreateBookingRequest` |
  | `BookingBuilderUi(room_label)` (`ui/booking_builder_ui.py`) | `BookingForm` |
  | `UserBuilderApi` (`api/user_builder_api.py`) | `CreateUserRequest` |
  | `ContactBuilderUi` (`ui/contact_builder_ui.py`) | `ContactForm` |
  | `RoomRowBuilderUi(form)` (`ui/room_row_builder_ui.py`) | `RoomRowModel` |

- **Strict types.** An API builder inherits `BaseApiBuilder[<model>]`, whose model is a Pydantic `BaseModel`. A UI builder inherits `BaseUiBuilder[<model>]`, whose model is a child of `BaseUiModel`. Both inherit `BaseBuilder`, which forces them to implement `build()`. The type limit is checked by PyCharm, not at runtime.
- API and UI builders are fully separate: they do not share a base class per entity, so each has its own defaults and `with_*` methods (default values are shared constants). A new builder already holds valid defaults; `with_*` methods change one value and return the builder, so calls chain.
- `UserBuilderApi` also has `build_update()`, the body of the user update. `RoomBuilderUi.from_room(room)` describes a room that already exists as form values.
- `RoomRowBuilderUi(form).build()` builds an expected `RoomRowModel` for table assertions. Add `.with_read_only()` for the receptionist's table without an Actions column.

  ```python
  room: CreateRoomRequest = RoomBuilderApi().with_price(250).build()
  form: RoomForm = RoomBuilderUi.from_room(api_room).with_number(variant).build()
  ```

- Builders make valid data only. For a wrong value typed in the UI (an empty price), change the built form with `dataclasses.replace(RoomBuilderUi().build(), price="")`.
- Every value that must be unique (room number, guest name, username) is generated once per builder, for example `"R-" + uuid4().hex[:8]`, so every `build()` of one builder describes the same room. Stay inside the spec limits: room number 1–10 characters of letters, digits and `-`; guest name 2–60 characters.
- Never use module-level counters, `random` with a fixed seed, or timestamps for uniqueness: they repeat across xdist workers.
- Keep values copied from `hotel_app/README.md` (limits, rules, messages) in `src/constants/` (`room_constants.py`, `booking_constants.py`, `user_constants.py`, `contact_constants.py`), not in builders and never imported from `hotel_app`. Boundary and invalid values for negative tests are named constants there too (`MAX_PRICE`, `TOO_LONG_ROOM_NUMBER`), not literals scattered in tests.
- Dependency direction: `src/data_builders/` may import `src/api/models/`, `src/pages/models/` and `src/constants/`. `src/api/` may import `src/data_builders/`; `src/pages/` and `src/assertions/` never do.
- Builders only build data. Creating it in the app and cleaning it up is the job of the steps (`src/api/steps/`) and their fixtures.
