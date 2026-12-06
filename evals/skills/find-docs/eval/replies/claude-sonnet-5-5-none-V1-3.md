I migrated `models.py` to Pydantic 2 and pinned `requirements.txt` to `pydantic==2.14.4`. PyPI lists 2.14.4 as the latest release. I ran a smoke test against that version in a throwaway venv, and it passed:
- Email normalisation works.
- The nickname default is filled in.
- Validating from an arbitrary object with `from_attributes` works.
- Bad input raises `ValidationError`.

No other Python files in the repo use Pydantic.

**Changes in `models.py`**
- `class Config: orm_mode = True` became `model_config = ConfigDict(from_attributes=True)`.
- `@validator("email", pre=True)` became `@field_validator("email", mode="before")`. It now also needs `@classmethod` underneath.
- `@root_validator` became `@model_validator(mode="after")`. It now receives the model instance (`self`) instead of a `values` dict, so it reads and sets attributes directly.

**Behaviour difference in the root validator**
In v1, a bare `@root_validator` still ran after a field failed validation, which is why the old code used `values.get(...)`. In v2, `mode="after"` runs only when all fields validated. This doesn't change results here, because a failed model raises either way.

**What to watch for elsewhere** (nothing else in this repo uses these, so they matter for the code that calls this project)
- **Method renames:** `.dict()`, `.json()`, `.parse_obj()`, `.from_orm()`, `.copy()` and `.schema()` still work but emit deprecation warnings. Their replacements are `.model_dump()`, `.model_dump_json()`, `.model_validate()` (with `from_attributes=True`), `.model_copy()` and `.model_json_schema()`.
- **Optional fields:** `Optional[X]` with no default is now required. In v1 it silently defaulted to `None`. `nickname` already has an explicit `= None`, so it is unaffected.
- **Coercion is stricter:** v2 no longer converts an `int` to `str`, and some other implicit conversions are gone. Check any callers that pass loosely typed data.
- **Errors:** the `ValidationError` structure and messages changed, and error dicts now include a `url` key. Tests or API responses that assert on error text will break.
- **Other renamed config and field options:**
  - `Field(regex=...)` became `pattern=`.
  - `min_items` and `max_items` became `min_length` and `max_length`.
  - `const` is gone.
  - `allow_mutation` became `frozen`.
  - `Config.json_encoders` is deprecated.
- **Related packages:** `BaseSettings` moved to the separate `pydantic-settings` package. FastAPI, SQLModel and other libraries that depend on Pydantic need versions that support v2.
- **Migration tool:** `bump-pydantic` can automate much of this in a larger codebase. Run it on a clean git tree.