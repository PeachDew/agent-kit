I've ported `models.py` to Pydantic 2. It works on pydantic 2.14.4, which I installed in a throwaway venv. These checks passed: email normalisation, the nickname default, an explicit nickname staying as given, building a `User` from a plain object via `model_validate`, and a bad `id` raising `ValidationError`. I ran it with `-W error` and got no deprecation warnings.

## What changed in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` + `@classmethod` |
| `@root_validator` taking a `values` dict | `@model_validator(mode="after")` that reads and sets attributes on `self` |

I also changed `requirements.txt` from `pydantic==1.10.13` to `pydantic==2.*`. If you want a tighter range, pin `>=2.14,<3`.

**One behaviour change in the model:** in v1, a plain `@root_validator` ran even when field validation had failed, and it got a `values` dict missing the failed fields. In v2, an `after` model validator only runs once every field is valid. For `default_nickname` this makes no practical difference, since the validation error still gets raised.

## What else to watch for

This repo has no other Python code, so these are the general upgrade risks rather than places I found in your code:

1. **Renamed methods.** Find these at call sites across the whole codebase:
   - `.dict()` → `model_dump()`
   - `.json()` → `model_dump_json()`
   - `parse_obj` / `from_orm` → `model_validate`
   - `parse_raw` → `model_validate_json`
   - `.copy()` → `model_copy()`
   - `.schema()` → `model_json_schema()`
   - `update_forward_refs()` → `model_rebuild()`
   - `__fields__` → `model_fields`

   The old names still work but give deprecation warnings, and `from_orm` only works with `from_attributes=True`.
2. **Less type coercion.** v2 no longer converts `int` to `str`, so `User(email=123, ...)` now fails where v1 gave `"123"`. Floats with a fractional part no longer truncate to `int`. If your inputs come from loosely typed sources (forms, CSV, ORM columns), test them.
3. **`Optional[X]` without a default is now required.** v1 quietly gave it a default of `None`. `nickname` already has `= None`, so it's fine, but check other models.
4. **`ValidationError` contents changed.** Error `type` strings, messages and `errors()` entries are different; entries now include `input` and `url`. Tests or API responses that match on error text will break.
5. **JSON schema output changed.** `Optional` fields now appear as `anyOf: [..., {"type": "null"}]`. Generated OpenAPI or client code will show a diff.
6. **Config keys renamed.** Examples: `allow_population_by_field_name` → `populate_by_name`, `anystr_strip_whitespace` → `str_strip_whitespace`, `schema_extra` → `json_schema_extra`. `BaseSettings` moved to the separate `pydantic-settings` package.
7. **Dependent libraries.** FastAPI, SQLModel and similar libraries need versions built for Pydantic v2 (FastAPI ≥ 0.100).
8. **Tools that help.**
   - The `bump-pydantic` tool automates most of the renaming.
   - `from pydantic.v1 import ...` lets you migrate models one at a time if the full switch is too big.
   - Running your tests with `-W error::DeprecationWarning` turns the remaining v1 calls into errors.

## Existing bug, left as is

A name made only of whitespace, like `name="   "`, makes `default_nickname` raise a bare `IndexError` from `split()[0]` instead of a `ValidationError`. v1 had the same bug.