I updated `models.py` and pinned `pydantic==2.14.4` in `requirements.txt`. 2.14.4 is the latest 2.x on PyPI today. I ran the model in a fresh venv with warnings turned into errors. It normalised the email, derived the nickname, and built a `User` from an attribute-style object, all without deprecation warnings. This repo has no test suite, so that is the only check I ran.

## Changes in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` plus `@classmethod` |
| `@root_validator` (post) | `@model_validator(mode="after")`, which is now an instance method that returns `self` |

Two behaviours differ in the root validator:
- **Validation failures:** a v1 post root validator still ran when a field had failed validation, so `values` could be missing keys. A v2 `mode="after"` validator only runs once every field has validated.
- **Assignment:** the validator now sets `self.nickname` directly. Without `validate_assignment`, that assignment is not re-validated.

## What else to check in the upgrade

I only had `models.py` and `requirements.txt`, so these come from knowing the v1 to v2 migration, not from your code:

- **Method renames:** `.dict()`, `.json()`, `.parse_obj()`, `.from_orm()`, `.copy()`, `.schema()` and `.parse_raw()` still work but emit deprecation warnings. Their replacements are `model_dump`, `model_dump_json`, `model_validate`, `model_validate` (with `from_attributes`), `model_copy`, `model_json_schema` and `model_validate_json`. Grep the rest of the codebase for these.
- **Optional fields:** in v2, `Optional[X]` with no default is required. In v1 it defaulted to `None`. `nickname` has an explicit default, so it is unaffected, but check any other models.
- **Stricter coercion:** v2 no longer converts everything silently. For example, `int` fields reject `"1.5"` and floats with a fractional part, and `str` fields reject ints. Input that v1 accepted may now raise.
- **Error format:** `ValidationError.errors()` output and messages changed, including the `type` strings and a new `url` key. Tests or API responses that match on them will break.
- **Other packages:** `BaseSettings` moved to the separate `pydantic-settings` package. FastAPI, SQLModel and similar libraries each need a version that supports Pydantic 2.
- **Python version:** the 2.14 line needs a recent Python. I installed it on 3.14, but I didn't check the minimum supported version.
- **Tooling:** the `bump-pydantic` codemod can handle much of the mechanical renaming across other files. Run it on a clean branch and review the diff.

The changes are uncommitted in the working tree.