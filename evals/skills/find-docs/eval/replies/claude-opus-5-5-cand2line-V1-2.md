I updated `models.py` for Pydantic 2.x and pinned `requirements.txt` to `pydantic==2.14.4`, the latest release on PyPI today. I ran it in a fresh virtualenv with deprecation warnings turned into errors, and it raised none. These cases behaved as expected:

- Email is trimmed and lowercased.
- The nickname is derived from the name when none is given, and an explicit nickname is kept.
- `User.model_validate(obj)` builds a `User` from an object with attributes, which is the v2 replacement for `orm_mode` and `from_orm`.
- A bad `id` raises a `ValidationError`.

There are no tests in the repo, so this was a manual check only.

## What changed in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` plus `@classmethod` |
| `@root_validator` working on a `values` dict | `@model_validator(mode="after")` working on `self` and returning `self` |

## Behaviour changes in this model

1. **`nickname` now counts as "set".** In v2, the after-validator assigns `self.nickname`, and that adds `nickname` to `model_fields_set`. In v1, changing the `values` dict did not count as setting the field. So `model_dump(exclude_unset=True)` will now include a nickname the model filled in itself. If anything depends on that, tell me and I'll change it.
2. **The nickname validator only runs on valid data.** In v1, `@root_validator` ran even when field validation failed, and a field that failed was missing from `values`. In v2, `mode="after"` runs only if every field validated. That is simpler, but any code that relied on the v1 behaviour will change.
3. **Plain `str` no longer accepts numbers.** v1 turned `email=123` into `"123"`. v2 rejects it. Before-mode validators still see the raw input.

## Elsewhere in the codebase

`models.py` is the only Python file in this repo, so I couldn't check any callers. Look for these when you move the rest of the project:

- **Renamed methods.** Old names still work in v2 but give deprecation warnings:
  - `.dict()` → `.model_dump()`
  - `.json()` → `.model_dump_json()`
  - `parse_obj` → `model_validate`
  - `parse_raw` → `model_validate_json`
  - `from_orm` → `model_validate`, which needs `from_attributes=True` in the model config
  - `.copy()` → `model_copy`
  - `schema()` → `model_json_schema()`
  - `__fields__` → `model_fields`
  - `update_forward_refs` → `model_rebuild`
- **`Optional[X]` without a default is now required.** It is no longer an implicit `= None`.
- **Settings moved.** `BaseSettings` is now in the separate `pydantic-settings` package.
- **Other config keys were renamed or removed:**
  - `allow_population_by_field_name` → `populate_by_name`
  - `anystr_strip_whitespace` → `str_strip_whitespace`
  - `allow_mutation` → `frozen`
  - `json_encoders` is deprecated in favour of `@field_serializer`
- **Error output and JSON Schema output differ.** Error types, messages, and `loc` formats changed, and the generated JSON Schema changed too. Tests or API clients that check these exactly will break.
- **Library compatibility.** FastAPI, SQLModel, and similar libraries need versions that support Pydantic v2.
- **Migration options.** `bump-pydantic` automates most renames. `pydantic.v1` lets you move modules one at a time, but on Python 3.14 (the version in my test environment) it isn't fully supported.