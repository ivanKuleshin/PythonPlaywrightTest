# Pydantic basics

Short notes on Pydantic, the library the API client uses for request and response models
(`src/api/models/requests/` and `src/api/models/responses/`).

## What it is

Pydantic turns plain data (a dict from JSON) into a typed object and checks it on the way. You
describe the data as a class with type hints. Pydantic reads the hints and does the checking.

```python
from pydantic import BaseModel


class LoginResponse(BaseModel):
    token: str
```

A model looks like a dataclass (see `docs/PYTHON.md`), but a dataclass does not check types and a
Pydantic model does.

## Main methods

| Method                           | What it does                                       |
| -------------------------------- | -------------------------------------------------- |
| `Model(field=value)`             | Build an object from keyword arguments, with checks |
| `Model.model_validate(data)`     | Build an object from a dict, with checks           |
| `model.model_dump()`             | Turn an object back into a dict                    |
| `Model.model_validate_json(text)` | Build an object from a JSON string                 |

```python
LoginResponse.model_validate({"token": "abc"})  # OK: LoginResponse(token='abc')
LoginResponse.model_validate({"token": 123})  # error: token must be a string
LoginResponse.model_validate({})  # error: token is missing
LoginResponse.model_validate({"token": "abc", "role": "admin"})  # OK: extra key is ignored

LoginResponse(token="abc").model_dump()  # {'token': 'abc'}
```

A failed check raises `pydantic.ValidationError`. Its message names the bad field and why.

## Defaults and optional fields

A field without a default is required. A field with a default is optional.

```python
class Room(BaseModel):
    number: str
    type: str
    description: str | None = None  # may be missing or null
    amenities: list[str] = []  # Pydantic copies the default for each object
```

## Why we use it

- **Request:** `LoginRequest(...).model_dump()` makes sure we send the right fields.
- **Response:** `LoginResponse.model_validate(response.json())` makes the client fail right away,
  with a clear message, if the app changes its answer. Without it the test would fail later with
  a confusing `KeyError`.
- The models are written by hand from `hotel_app/README.md`, never imported from `hotel_app`.

## Example: `src/api/clients/auth/login_client.py`

```python
body: LoginRequest = LoginRequest(username=username, password=password)
response = self._check(self._request.post(Endpoints.LOGIN, data=body.model_dump()))
return LoginResponse.model_validate(response.json())
```
