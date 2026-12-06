I updated `models.py` for Pydantic 2.14.4, the latest release on PyPI today, and pinned that version in `requirements.txt`. Under 2.14.4 with deprecation warnings turned into errors, the model imports cleanly, the email is lowercased and stripped, the nickname is filled in from the name, `model_validate` works on an object with attributes, and invalid input still raises `ValidationError`. I couldn't run the old 1.10 version for a side-by-side comparison, and the repo has no tests.

## What changed in `models.py`

| Pydantic 1.10 | Pydantic 2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` plus `@classmethod` |
| `@root_validator` working on a `values` dict | `@model_validator(mode="after")`, which works on the built model (`self`) and returns `self` |

## What else to watch for

**Renamed methods in calling code.** No other Python files are in this repo, so any code that uses `User` lives elsewhere. Search it for these. The old names still work in v2 but raise deprecation warnings, and they are slated for removal in v3:
- `.dict()` → `.model_dump()`
- `.json()` → `.model_dump_json()`
- `.copy()` → `.model_copy()`
- `parse_obj` → `model_validate`
- `parse_raw` → `model_validate_json`
- `from_orm` → `model_validate(obj)`. This only works when `from_attributes=True`, which `User` has.
- `.schema()` → `.model_json_schema()`
- `__fields__` → `model_fields`
- `update_forward_refs` → `model_rebuild`

**Things that behave differently with no error:**
- **Type coercion is stricter.** v1 turned `123` into `"123"` for a `str` field; v2 rejects it. Floats like `1.5` are no longer cut down to `1` for an `int` field. Numeric strings are still accepted for `int`: I checked that `id='5'` still becomes `5`.
- **The nickname step runs only after every field passes validation.** In v1, `default_nickname` also ran when a field had failed, with that field missing from `values`. If you relied on that, it's gone.
- **`Optional[str]` no longer means "may be left out".** In this model `nickname` has a default of `None`, so nothing changes here. In other models, an `Optional[X]` field without a default is now required.
- **Changes after creation aren't checked.** `self.nickname = ...` inside the validator is fine, because `validate_assignment` is off. If you turn it on later, that assignment would trigger validation again, inside the validator.

**Dependencies.** Libraries that use Pydantic, such as FastAPI and SQLModel, need versions that support Pydantic 2. If some code can't move yet, `pydantic.v1` is a temporary way to keep using the old API.

## Existing bug (not fixed)

A name that is empty or only spaces, like `"   "`, crashes `default_nickname` with an `IndexError` instead of a `ValidationError`. I hit this while testing. The v1 code has the same logic, so the bug isn't new to the upgrade. Fixing it is a one-line guard on `self.name.split()`, if you want it.