I updated `models.py` and bumped `requirements.txt` from `pydantic==1.10.13` to `pydantic==2.14.4`, the latest 2.x on PyPI today. I ran the model under 2.14.4. Email normalisation, the nickname default, and loading from an object with attributes all behave as before. That was a quick script, not a test suite, and the repo has none.

**Changes in `models.py`**
- `class Config: orm_mode = True` became `model_config = ConfigDict(from_attributes=True)`.
- `@validator("email", pre=True)` became `@field_validator("email", mode="before")`. It now also needs `@classmethod` under it.
- `@root_validator` became `@model_validator(mode="after")`. It is now an instance method that works on `self` instead of a `values` dict.

**One behaviour difference**
- The v1 `@root_validator` ran even when a field had already failed validation.
- A v2 `mode="after"` validator runs only if all fields validated, so `default_nickname` is skipped for invalid input.
- That is harmless here, because invalid input raises anyway.
- If you later add a validator that depends on partial results, use `mode="wrap"` or `mode="before"`.

**Other things to watch for**

This repo contains only `models.py` and `requirements.txt`, so I couldn't check any callers. Search your other code and dependencies for these:

- **Renamed methods.** v1 names still work in v2 but emit deprecation warnings.
  - `.dict()` is now `.model_dump()`.
  - `.json()` is now `.model_dump_json()`.
  - `parse_obj` is now `model_validate`.
  - `parse_raw` is now `model_validate_json`.
  - `from_orm` is now `model_validate`. Use it with `from_attributes=True`, as in `User.model_validate(obj)`.
  - `.copy()` is now `.model_copy()`.
  - `__fields__` is now `model_fields`.
  - `schema()` is now `model_json_schema()`.
- **`Optional[X]` has no implicit default.** `Optional[X]` with no `= None` is now a required field. Here `nickname` already has `= None`, so it's fine. Check this in any other models.
- **Stricter type coercion.** Some v1 coercions are now rejected. For example, `int` fields no longer accept floats with a fractional part, and `str` fields no longer accept `int`. Test with real payloads.
- **Error output changed.** Error messages, `loc`, `type` and `ctx` differ from v1, and `errors()` entries now include a `url`. Anything that parses error dicts or asserts on messages in tests will need updating.
- **Third-party packages.** Libraries built on Pydantic 1 may be incompatible, such as older FastAPI, SQLModel, pydantic-settings users, or plugins. `BaseSettings` moved to the separate `pydantic-settings` package. Check each dependency's supported Pydantic range before pinning.
- **Migration helper.** `bump-pydantic` can rewrite call sites automatically. Review its diff.
- **Python version.** v2 needs a recent Python (3.9 or later in current releases). Confirm against your runtime.