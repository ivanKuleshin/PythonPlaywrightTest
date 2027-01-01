# Python basics

Short notes on Python features that appear in this project.

## Dunder methods

A dunder (double underscore) method, also called a magic or special method, is a method with a
name like `__init__`. You rarely call it yourself: Python calls it when you use the matching
syntax. Defining it in your class makes your objects work with that syntax.

| Method                  | Python calls it for           | Typical use                               |
| ----------------------- | ----------------------------- | ----------------------------------------- |
| `__init__(self, ...)`   | `Room(...)`                   | Set up a new object                       |
| `__repr__(self)`        | `repr(x)`, debugger, pytest   | Readable text for developers              |
| `__str__(self)`         | `str(x)`, `print(x)`          | Readable text for users                   |
| `__eq__(self, other)`   | `a == b`                      | Define when two objects are equal         |
| `__len__(self)`         | `len(x)`                      | Size of a collection-like object          |
| `__getitem__(self, i)`  | `x[i]`                        | Index or key access                       |
| `__contains__(self, i)` | `i in x`                      | Membership check                          |
| `__iter__(self)`        | `for i in x`                  | Make an object loopable                   |
| `__call__(self, ...)`   | `x(...)`                      | Make an object callable like a function   |
| `__enter__` / `__exit__`| `with x:`                     | Setup and cleanup (context manager)       |
| `__add__(self, other)`  | `a + b`                       | Operator overloading (`-`, `*`, `/` too)  |

```python
class RoomList:
    def __init__(self, numbers: list[str]) -> None:
        self.numbers: list[str] = numbers

    def __repr__(self) -> str:
        return f"RoomList({self.numbers!r})"

    def __len__(self) -> int:
        return len(self.numbers)

    def __getitem__(self, index: int) -> str:
        return self.numbers[index]

    def __contains__(self, number: str) -> bool:
        return number in self.numbers


rooms: RoomList = RoomList(["R-1", "R-2"])
print(rooms)  # RoomList(['R-1', 'R-2'])   -> __repr__
len(rooms)  # 2                          -> __len__
rooms[0]  # 'R-1'                      -> __getitem__
"R-2" in rooms  # True                       -> __contains__
for number in rooms:  # works too: Python falls back to __getitem__
    print(number)
```

A context manager runs code on entering and leaving a `with` block, even when an error happens.
Playwright uses this: `with sync_playwright() as p:` starts the driver and stops it at the end.

```python
class Timer:
    def __enter__(self) -> "Timer":
        print("start")
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        print("stop")


with Timer():
    print("working")  # start, working, stop
```

### Quick example: `/` on a `Path`

On numbers `/` divides. A `pathlib.Path` defines `__truediv__`, so `/` joins path parts on every
operating system. `src/config.py` uses it:

```python
Path(__file__).parent.parent / "tests" / ".env"  # <repo root>/tests/.env
```

Overload an operator only when its meaning is obvious, as with `Path`. Otherwise use a named
method such as `room.price_for(nights)`.

## Underscores in names

| Name       | Called                | Meaning                                                            |
| ---------- | --------------------- | ------------------------------------------------------------------ |
| `__name__` | dunder (magic) method | Special hook that Python calls for you (`__init__`, `__file__`)    |
| `_name`    | internal, "private"   | Convention only: do not use from outside the class or module       |
| `__name`   | name mangling         | Python renames it to `_Class__name` to avoid clashes in subclasses |

## Decorators

A decorator is an `@` line above a function or class. It passes the function or class through
another function first, and uses what comes back instead.

```python
@dataclass(frozen=True)
class Settings: ...


# is the same as
Settings = dataclass(frozen=True)(Settings)
```

### Main built-in and standard-library decorators

| Decorator                         | What it does                                                        |
| --------------------------------- | ------------------------------------------------------------------- |
| `@property`                       | Method read like an attribute: `room.label` instead of `room.label()` |
| `@name.setter`                    | Runs code when `room.label = ...` is assigned                       |
| `@staticmethod`                   | Method that does not use `self` or the class; just lives in the class |
| `@classmethod`                    | Method that receives the class (`cls`); often an alternative constructor |
| `@functools.cache`                | Remember results per arguments, so repeated calls are instant       |
| `@functools.wraps(func)`          | Used inside your own decorator to keep the wrapped function's name  |
| `@dataclass`                      | Generates `__init__`, `__repr__`, `__eq__` from annotated fields    |
| `@abc.abstractmethod`             | Subclasses must implement this method                               |
| `@contextlib.contextmanager`      | Build a `with` helper from a generator function, no dunder methods needed |

With `@contextmanager`, the generator code before `yield` runs when the `with` block starts.
Execution pauses at `yield` while the block runs, then resumes afterward. This lets one function
set up an operation, let the caller do work, and then check or clean up. An exception from the
block is raised at `yield`; unless the generator catches it, it propagates normally.

```python
from collections.abc import Iterator
from contextlib import contextmanager


@contextmanager
def working() -> Iterator[None]:
    print("start")
    yield
    print("finish")


with working():
    print("inside")  # start, inside, finish
```

```python
from functools import cache


class Room:
    def __init__(self, number: str, price: int) -> None:
        self.number: str = number
        self.price: int = price

    @property
    def label(self) -> str:
        return f"Room {self.number} ({self.price} EUR)"

    @classmethod
    def from_text(cls, text: str) -> "Room":
        number, price = text.split(":")
        return cls(number, int(price))

    @staticmethod
    def is_valid_price(price: int) -> bool:
        return 1 <= price <= 10_000


room: Room = Room.from_text("R-1:80")
room.label  # 'Room R-1 (80 EUR)'  (no parentheses)
Room.is_valid_price(0)  # False


@cache
def slow_square(n: int) -> int:
    return n * n  # computed once per n, then taken from the cache
```

### Writing your own decorator

A decorator is a function that takes a function and returns a new one that wraps it:

```python
from functools import wraps


def log_calls(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        return func(*args, **kwargs)

    return wrapper


@log_calls
def login(user: str) -> None: ...
```

### Decorators in this project

- `@pytest.fixture`: marks a function as a fixture that tests can request by name.
- `@pytest.mark.parametrize(...)`: runs one test several times with different data.
- `@pytest.mark.regression` (also `smoke`): tags a test so `-m regression` can select it.
- `@dataclass(frozen=True)`: see the next section.

## Dataclasses

`@dataclass` writes `__init__`, `__repr__` and `__eq__` for a class from its annotated fields.
`frozen=True` makes the fields read-only: assigning to one after creation raises an error.

```python
@dataclass(frozen=True)
class Settings:
    base_url: str


settings: Settings = Settings(base_url="http://127.0.0.1:8765")
settings.base_url = "x"  # raises FrozenInstanceError
```

## Variable visibility (scope)

Visibility means where in the code a name can be seen and used.

### Scope levels (LEGB)

When Python meets a name, it looks in four places, from the closest to the farthest, and uses the
first match:

1. **L**ocal: inside the current function (parameters and variables assigned there).
2. **E**nclosing: in an outer function, when functions are nested.
3. **G**lobal: at the top level of the module (the file).
4. **B**uilt-in: names Python provides everywhere (`len`, `print`, `str`).

```python
limit: int = 10  # global (module level)


def check(value: int) -> bool:
    margin: int = 2  # local: exists only while check() runs
    return value < limit + margin


print(margin)  # NameError: margin is not visible here
```

A function can read a global name. To rebind it you need the `global` keyword (and
`nonlocal` for an enclosing function), but avoid both: pass values in as parameters and return
results instead.

### Variables in classes

| Where it is defined                | Visible as                           | Shared?                        |
| ---------------------------------- | ------------------------------------ | ------------------------------ |
| In the class body (`PATH = "/login"`) | `LoginPage.PATH`, `self.PATH`     | One value shared by all objects |
| In `__init__` (`self.page = page`) | `obj.page`                           | Separate per object            |

### "Private" in Python is a convention

Python has no `private` or `public` keywords. Every name can be reached from outside. Names are
marked instead:

- `name`: public, part of the module's or class's interface.
- `_name`: internal. Other code should not use it, and `from module import *` skips it.
- `__name`: name mangling (see "Underscores in names"). Not real privacy either.
- `NAME` in capitals: a constant by convention, for example `HEADER_AND_ONE_ROW`.

### Example: `settings` in `src/config.py`

```python
@dataclass(frozen=True)
class Settings: ...


settings: Settings = Settings(...)
```

- `settings` is a **module-level (global) variable** with a public name, so any file can write
  `from config import settings`.
- Python runs a module once and caches it, so every import gets the **same object**. The
  environment and `tests/.env` are read once, when `config.py` is first imported.
- The usual risk of globals is code changing them from a distance. `frozen=True` removes it:
  nobody can assign `settings.base_url = ...`.
- Rebinding the name `settings` in your own module does not affect other files, because each
  module has its own global names.
- The values are fixed at import time. Changing an environment variable after pytest has started
  has no effect.
