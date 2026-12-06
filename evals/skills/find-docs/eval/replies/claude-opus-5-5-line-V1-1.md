I rewrote `models.py` for Pydantic 2 and pinned `requirements.txt` to `pydantic==2.14.4`, the newest release on PyPI today. I tested it in a throwaway virtual environment with deprecation warnings turned into errors. Email normalisation, the nickname default, building a `User` from an ORM-style object and the validation errors all worked, with no warnings.

## What changed in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` plus `@classmethod` |
| `@root_validator` working on a `values` dict | `@model_validator(mode="after")` working on `self`, returning `self` |

## Behaviour changes in the model itself

- **The nickname validator now runs only if every field passed validation.** In v1, a plain `@root_validator` still ran when a field had failed; that field was just missing from `values`. The v2 "after" validator is skipped in that case. The result is the same for valid input, and invalid input still raises.
- **Fields typed `str` no longer accept numbers.** v1 turned `email=1` into `"1"`, but v2 rejects it. Your `isinstance(v, str)` check passes non-strings through unchanged, so they still fail. If any caller sends non-strings for `email` or `name`, add `coerce_numbers_to_str=True` to the config or convert them first.
- **`Optional[str]` is still optional here** because it has the `= None` default. In v2 an `Optional[X]` field without a default is required. That doesn't affect this model, but it will catch out any other models you write.

## Elsewhere in the upgrade

This repo has no other Python files, so I couldn't check what calls the model. In code outside it, look for:

- **Renamed methods.** `.dict()` → `.model_dump()`, `.json()` → `.model_dump_json()`, `parse_obj` → `model_validate`, `parse_raw` → `model_validate_json`, `from_orm` → `model_validate(obj)` (this needs `from_attributes`, which `User` has), `.copy()` → `.model_copy()`, `.schema()` → `.model_json_schema()`, `update_forward_refs` → `model_rebuild`. The old names still work but raise deprecation warnings.
- **Validation is stricter in general**, beyond the number-to-string case. For example, floats with a fractional part are no longer truncated to `int`. Run your tests against real data.
- **Validation errors look different.** The error types and messages in `ValidationError` have changed, so any test or API response that matches on error text will break.
- **Some settings moved or changed.** `BaseSettings` is now in the separate `pydantic-settings` package. Config keys were renamed, e.g. `allow_population_by_field_name` → `populate_by_name` and `anystr_strip_whitespace` → `str_strip_whitespace`.
- **Libraries that depend on Pydantic** (FastAPI, SQLModel, etc.) need versions that support v2.
- **`bump-pydantic`** is the official codemod for rewriting the rest of a codebase. For code you can't migrate yet, `pydantic.v1` still provides the old API.