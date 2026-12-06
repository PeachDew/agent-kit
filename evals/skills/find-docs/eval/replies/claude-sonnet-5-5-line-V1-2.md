I updated `models.py` for Pydantic 2 and pinned `requirements.txt` to `pydantic==2.14.4`, the latest 2.x on PyPI today. I ran the new model under 2.14.4. It lowercases and strips the email, fills `nickname` from the first word of `name`, coerces `id="1"` to `1`, and loads from an attribute object.

**Changes in `models.py`**
- `class Config: orm_mode = True` is now `model_config = ConfigDict(from_attributes=True)`. `User.from_orm(obj)` is replaced by `User.model_validate(obj)`.
- `@validator("email", pre=True)` is now `@field_validator("email", mode="before")` with `@classmethod` underneath.
- `@root_validator` is now `@model_validator(mode="after")`. It takes `self` and returns `self`, instead of working on a `values` dict.
  - The old validator ran even when a field had failed validation, so `values` could be missing keys. The new one only runs after every field has validated. Your `.get()` guards are no longer needed.
  - If you ever need the old pre-validation behaviour, use `mode="before"`. It receives the raw input, which may not be a dict.
- I didn't touch one existing quirk. A `name` of only whitespace, such as `"  "`, raises `IndexError` in the nickname default.

**What else to watch for**

I checked only `models.py` and `requirements.txt`, which are the only tracked files. The points below are general Pydantic 1 to 2 differences, and I haven't checked them against your other code.
- **Renamed methods.** The v1 names still work but emit deprecation warnings. Search your code for the old ones:

  | v1 | v2 |
  |---|---|
  | `.dict()` | `.model_dump()` |
  | `.json()` | `.model_dump_json()` |
  | `.copy()` | `.model_copy()` |
  | `parse_obj` | `model_validate` |
  | `parse_raw` | `model_validate_json` |
  | `schema()` | `model_json_schema()` |

- **`Optional` fields are now required.** In v1, `x: Optional[int]` with no default meant "not required, defaults to None". In v2 it is required but nullable. Your `nickname` has an explicit `= None`, so it is fine. Check any other models for this.
- **Stricter type coercion.** v2 no longer converts some values silently. For example, an `int` is not accepted for a `str` field, and a float with a fractional part is rejected for an `int` field. Run your tests or real payloads through the models.
- **Validation errors.** The message wording changed, and `e.errors()` now includes `type`, `url` and sometimes `ctx`. Anything that matches on error strings or `type` codes will break.
- **Third-party packages.** FastAPI, SQLModel, pydantic-settings and similar libraries need versions that support Pydantic 2. `BaseSettings` moved to the separate `pydantic-settings` package. If you use any of these, check them before deploying.
- **Python version.** 2.14.4 requires Python 3.10 or later, so check your runtime and CI.
- **Migration tooling.** The official `bump-pydantic` tool automates most of the renames above. I used none of it for this change.