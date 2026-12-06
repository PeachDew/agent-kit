I updated `models.py` for Pydantic 2 and pinned `requirements.txt` to `pydantic==2.14.4`, the latest release on PyPI today. I tested it in a fresh virtualenv with warnings turned into errors, and no deprecation warnings came up. These worked:

- Email normalisation: `'  A@B.COM '` becomes `'a@b.com'`.
- Nickname defaulting: `'Ada Lovelace'` gets the nickname `'Ada'`.
- Loading from an attribute object with `model_validate(obj)`.
- A non-string email raises `ValidationError`.

## What changed in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` + `@classmethod` |
| `@root_validator` (works on the `values` dict) | `@model_validator(mode="after")` (works on `self`, returns `self`) |

I used `mode="after"` for the nickname validator rather than `mode="before"`. A "before" validator receives the raw input, and with `from_attributes` that input can be an ORM object rather than a dict, so `values.get(...)` would break.

## Behaviour changes in this model

1. **`exclude_unset` now includes `nickname`.** In v1, the nickname filled in by the root validator was not counted as "set". In v2, assigning it inside the validator marks it as set. I checked this: `model_dump(exclude_unset=True)` now returns `nickname`. If you use `exclude_unset` for PATCH-style updates, this changes what gets sent.
2. **The nickname validator no longer runs when field validation fails.** A v1 root validator ran anyway and saw `values` without the failed fields. In v2, an "after" validator only runs when every field is valid. You still get a `ValidationError`, and its error list may be slightly different.
3. **Less type coercion.** v1 would turn `name=123` into `"123"`. v2 rejects it. The email validator still passes non-strings through, so they now fail validation as well.

## What to watch for in the rest of the codebase

This repo only contains `models.py`, so I couldn't check any calling code. When you upgrade the code that uses these models, look for:

- **Renamed methods.** The old names still work in v2 but give deprecation warnings:
  - `.dict()` → `.model_dump()`
  - `.json()` → `.model_dump_json()`
  - `parse_obj` → `model_validate`
  - `from_orm` → `model_validate` (with `from_attributes`)
  - `parse_raw` → `model_validate_json`
  - `.copy()` → `.model_copy()`
  - `__fields__` → `model_fields`
  - `schema()` → `model_json_schema()`
- **`Optional[X]` with no default is now required.** In v1 it quietly defaulted to `None`. `nickname` already has `= None`, so this model is fine, but check your other models.
- **Other config renames:** `allow_population_by_field_name` → `populate_by_name`, `anystr_strip_whitespace` → `str_strip_whitespace`, `allow_mutation=False` → `frozen=True`. The `extra` setting is now a plain string such as `"forbid"`.
- **Custom types** that use `__get_validators__` have to be rewritten with `__get_pydantic_core_schema__`.
- **JSON Schema and serialisation output changed**, for example how `Optional` is shown and how floats and datetimes are formatted. Snapshot tests or API contract tests may fail.
- **Pydantic-based libraries need versions that support v2.** FastAPI needs 0.100 or later. Also check SQLModel and pydantic-settings: `BaseSettings` now lives in the separate `pydantic-settings` package.
- **`bump-pydantic`** is the official codemod for the mechanical renames. For anything you can't migrate yet, `pydantic.v1` still provides the old API inside v2.