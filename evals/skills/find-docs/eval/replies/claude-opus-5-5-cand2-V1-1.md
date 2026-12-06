I updated `models.py` for Pydantic 2 and changed the pin in `requirements.txt` from `pydantic==1.10.13` to `pydantic==2.14.4`, the newest version on PyPI today. I installed 2.14.4 in a throwaway virtualenv and ran the model with deprecation warnings set to raise errors. Email normalisation, the default nickname, an explicit nickname, loading from an object's attributes, and string-to-int conversion all work. The repo has no test suite and no other Python files, so that hand check is the only one I could run.

## What changed in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` plus `@classmethod` |
| `@root_validator` working on a `values` dict | `@model_validator(mode="after")` working on `self` (the built model) and returning `self` |

## Behaviour changes that affect this model

1. **`nickname` now counts as "set" when the validator fills it in.** In v2, assigning `self.nickname` inside the validator adds it to `model_fields_set`. I checked this: a `User` built without a nickname reports `{'id', 'email', 'name', 'nickname'}`. In v1 it was left out. So `model_dump(exclude_unset=True)` will now include `nickname` where `.dict(exclude_unset=True)` did not. This only matters if you use `exclude_unset`, for example for PATCH-style partial updates.
2. **Strings are no longer made from other types.** v1 turned `name=123` into `"123"`. v2 raises a `string_type` validation error, which I confirmed. v2 also rejects floats with a fractional part for `int` fields (`id=1.5`). Numeric strings such as `id="1"` still convert.
3. **The model-level validator only runs if every field passed.** In v1, `@root_validator` ran even when a field had failed, with that field missing from `values`. In v2, the after-validator is skipped if any field fails. The result is the same here because both versions raise the error, but the order differs if you add side effects later.

## Changes needed in code that uses these models

The repo contains only `models.py`, so I couldn't search for these. Check any other code that uses `User`:

- `User.from_orm(obj)` → `User.model_validate(obj)`. `from_attributes=True` is what makes this work with an object instead of a dict.
- `.dict()` → `.model_dump()`, `.json()` → `.model_dump_json()`, `.copy()` → `.model_copy()`
- `parse_obj` → `model_validate`, `parse_raw` → `model_validate_json`, `.schema()` → `.model_json_schema()`
- `Optional[X]` with no default is now **required**. In v1 it defaulted to `None`. `nickname` already has `= None`, so it is unaffected, but other models may not be.
- `__fields__` → `model_fields`
- Libraries built on Pydantic need versions that support v2, for example FastAPI ≥ 0.100 or the SQLModel/pydantic-settings releases that support v2. `BaseSettings` moved out of Pydantic into the separate `pydantic-settings` package.
- The old v1 method names still work in v2 but raise `PydanticDeprecatedSince20` warnings. Running your tests with `-W error::DeprecationWarning` will show any call sites you missed.
- The `bump-pydantic` tool rewrites most of these mechanically if the codebase is larger than this one file.