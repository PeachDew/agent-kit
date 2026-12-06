I updated `models.py` for Pydantic 2.14.4, the latest 2.x on PyPI today. I ran it in a throwaway venv with 2.14.4 and checked three cases. Email normalisation works, nickname defaults to the first word of `name`, and `User.model_validate` on an attribute-style object works. I did not touch `requirements.txt`, which still pins `pydantic==1.10.13`, so change it to `2.14.4` or `pydantic>=2,<3`.

**Changes in `models.py`**
- `class Config: orm_mode = True` is now `model_config = ConfigDict(from_attributes=True)`.
- `@validator("email", pre=True)` is now `@field_validator("email", mode="before")`, stacked with `@classmethod`.
- `@root_validator` is now `@model_validator(mode="after")`. It takes `self` instead of a `values` dict and returns `self`. Pydantic v1's post root validator ran even when field validation had failed. An after-validator only runs once every field has validated.

**What to check elsewhere**

This repo only contains `models.py` and `requirements.txt`, so these items come from my knowledge of the v1-to-v2 migration, not from your code.
- **Method renames.** `.dict()`, `.json()`, `.parse_obj()`, `.from_orm()` and `.copy()` still work but warn. They map to `model_dump()`, `model_dump_json()`, `model_validate()`, `model_validate()` (with `from_attributes=True`) and `model_copy()`. `parse_raw` and `schema()` are deprecated too. Search callers for all of these.
- **`Optional` fields.** In v2, `Optional[X]` with no default is required. It was implicitly `None` in v1. `User.nickname` already has `= None`, so it is unaffected. Check your other models.
- **Stricter coercion.** v2 no longer coerces int to str, for example. `str` fields now reject `123`, and `"1.5"` is not accepted for `int`. Callers that pass loosely typed data (JSON from clients, ORM rows) may start failing validation.
- **Errors.** `ValidationError` output changed: new error `type` strings, a `url` field, and different messages. Tests or API clients that match on the old text or on `.errors()` will break.
- **Other changes that may affect you:**
  - Validators: v2 validators raise `ValueError` or `AssertionError`, not `TypeError`. `@validator` and `@root_validator` are deprecated in v2.
  - Custom types: `__get_validators__` is replaced by `__get_pydantic_core_schema__`.
  - `BaseSettings`: it moved to the separate `pydantic-settings` package.
  - JSON Schema: generated output differs, which matters if you publish an OpenAPI spec.
- **Dependencies.** FastAPI, SQLModel, and similar libraries need versions that support Pydantic 2. Anything else that pins `pydantic<2` will conflict at install time.
- **Tooling.** The `bump-pydantic` codemod automates much of the rename work for larger codebases. The mypy plugin is now `pydantic.mypy`.