I rewrote `models.py` for Pydantic 2. I ran it against Pydantic 2.14.4 (the latest on PyPI) with `-W error`, and it raised no deprecation warnings. I checked these behaviours:
- Email normalisation lowercases and strips the input.
- The nickname defaults to the first word of the name, and an explicit nickname is kept.
- `model_validate` works on a plain object.
- A bad `id` raises `ValidationError`.

I did not run your own code or any tests, because the repo has only `models.py` and `requirements.txt`.

## What changed in `models.py`
- `class Config: orm_mode = True` became `model_config = ConfigDict(from_attributes=True)`.
- `@validator("email", pre=True)` became `@field_validator("email", mode="before")`. It also needs `@classmethod` underneath, which v1 didn't require.
- `@root_validator` became `@model_validator(mode="after")`. It now takes `self` and mutates the instance instead of receiving a `values` dict. The v1 version ran with `skip_on_failure=False`, so it saw partially validated data. The v2 "after" validator only runs once all fields have passed.

I did not change `requirements.txt`, which still pins `pydantic==1.10.13`. Bump it yourself, for example to `pydantic>=2,<3`.

## What else to watch for
Your repo has only this one file, so these come from the Pydantic 2 migration guide. I haven't checked them against code I can't see.

- **Callers of the old API.** These v1 methods still work in v2 but emit deprecation warnings: `.dict()`, `.json()`, `.parse_obj()`, `.parse_raw()`, `.copy()`, `.schema()` and `.from_orm()`. The replacements are `model_dump()`, `model_dump_json()`, `model_validate()`, `model_validate_json()`, `model_copy()`, `model_json_schema()` and `model_validate(obj)` with `from_attributes`. Run your tests with `-W error::DeprecationWarning` to find them.
- **`Optional` fields.** `Optional[X]` with no default is now required in v2. Your `nickname` has `= None`, so it is unaffected. Check any other models.
- **Type coercion is stricter.** Examples are `int` no longer accepting floats with a fractional part and `str` no longer accepting numbers. Error messages and the `ValidationError` structure also changed, so tests that assert on error text or `.errors()` will break.
- **`BaseSettings`** moved to the separate `pydantic-settings` package.
- **Other validator features:** `each_item`, `always` and `allow_reuse` are gone. Replace `__root__` models with `RootModel`, and `Field(regex=...)` with `pattern=...`.
- **Third-party libraries.** Anything built on Pydantic 1 (FastAPI, SQLModel and others) needs a release that supports v2. Check them before you bump the pin.
- **Escape hatch.** `pip install bump-pydantic` automates much of the mechanical rewriting. I didn't use it here.