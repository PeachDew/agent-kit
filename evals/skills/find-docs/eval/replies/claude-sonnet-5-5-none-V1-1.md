I updated `models.py` and bumped `requirements.txt` to `pydantic==2.14.4`, the latest 2.x on PyPI. I ran the model on 2.14.4 in a throwaway venv with warnings treated as errors. Email normalisation, the nickname default, loading from an ORM-style object and `ValidationError` on bad input all behaved as before.

## Changes in `models.py`
- `class Config: orm_mode = True` is now `model_config = ConfigDict(from_attributes=True)`.
- `@validator("email", pre=True)` is now `@field_validator("email", mode="before")`. It also needs `@classmethod` underneath.
- `@root_validator` (post) is now `@model_validator(mode="after")`. It receives the model instance instead of a `values` dict, mutates `self`, and returns `self`.

## Behaviour changes to check
- **After-validators skip failed models.** A v1 `@root_validator` without `skip_on_failure=True` still ran when a field failed validation, with the failed field missing from `values`. The v2 `mode="after"` validator only runs if every field passed. `default_nickname` doesn't depend on the old behaviour, but any validator of yours that does will change.
- **`Optional[X]` is now required.** `nickname: Optional[str] = None` is fine because it has a default. In v1 a bare `x: Optional[int]` was implicitly optional. In v2 it must be passed. The only field of this kind in `models.py` has a default, so nothing here is affected.
- **Stricter coercion.** v2 no longer converts some types silently. Examples are `int` to `str`, and floats with a fractional part to `int`. `id="1"` still works in the default lax mode.
- **Error messages and structure changed.** The error format is different, and `ValidationError.errors()` now includes `type`, `url` and `ctx`. Tests or API clients that match error strings or `type` codes will break.

## Rest of the project
This repo contains only `models.py` and `requirements.txt`, so I couldn't check the calling code. Search it for these v1 APIs. They still work in v2 but emit deprecation warnings, and they are scheduled for removal:
- `.dict()` → `.model_dump()`
- `.json()` → `.model_dump_json()`
- `.parse_obj()` → `.model_validate()`
- `.parse_raw()` → `.model_validate_json()`
- `.from_orm()` → `.model_validate()`
- `.copy()` → `.model_copy()`
- `.schema()` → `.model_json_schema()`
- `.construct()` → `.model_construct()`

JSON schema output also differs. For example, `Optional` fields are now `anyOf` with `null`. This matters if you publish OpenAPI or schema snapshots.

## Dependencies
- `BaseSettings` moved to the separate `pydantic-settings` package.
- FastAPI, SQLModel and similar libraries need versions that support Pydantic 2, so check their pins.
- Run your tests with `-W error::DeprecationWarning` to surface the remaining v1 usages.
- The `bump-pydantic` codemod can automate most of the renames across a larger codebase.

I haven't checked how far each of these libraries' pins constrain the Pydantic version, because the repo doesn't use them.