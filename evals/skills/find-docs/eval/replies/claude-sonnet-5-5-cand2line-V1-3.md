`models.py` is migrated and `requirements.txt` is bumped to `pydantic==2.14.4`, the latest release on PyPI today. I ran the model under Pydantic 2.14.4 with warnings treated as errors. ORM-style input, email normalisation, nickname defaulting and validation errors all behaved correctly. Nothing else exists in the repo, so I checked nothing beyond `models.py`.

**Changes in `models.py`**
- `class Config: orm_mode = True` is now `model_config = ConfigDict(from_attributes=True)`.
- `@validator("email", pre=True)` is now `@field_validator("email", mode="before")` with `@classmethod` beneath it.
- `@root_validator` is now `@model_validator(mode="after")`. It receives the model instance instead of a `values` dict, so it assigns `self.nickname` and returns `self`.
- `Self` comes from `typing_extensions`, which Pydantic 2 already depends on.

**What to watch for in the rest of your code** (from the v2 migration guide, not from your code, which I haven't seen)
- **Renamed methods:** `parse_obj` becomes `model_validate`, `parse_raw` becomes `model_validate_json`, `from_orm` becomes `model_validate` (needs `from_attributes=True`), `.dict()` becomes `.model_dump()`, `.json()` becomes `.model_dump_json()`, and `.copy()` becomes `.model_copy()`. The old names still work but emit deprecation warnings.
- **`Optional[T]` is now required.** Without a default it must be passed, though `None` is allowed. Your `nickname` is fine because it has `= None`. Check any other `Optional[...]` fields without defaults.
- **Stricter coercion.** v2 is stricter than v1 about some conversions. For example, it no longer turns an int into a `str` silently. Run your tests against real payloads.
- **Validator changes:**
  - `each_item` is gone. Use `list[Annotated[int, Field(ge=0)]]` instead.
  - `always=True` now also runs the standard type validators on defaults.
  - `values` becomes `info.data` in `@field_validator`. It only holds fields declared earlier.
  - `@root_validator(pre=True)` becomes `@model_validator(mode="before")`, which is a classmethod receiving raw input.
- **Other config renames:** `allow_population_by_field_name` becomes `populate_by_name`, `schema_extra` becomes `json_schema_extra`, and `.schema()` becomes `.model_json_schema()`.
- **`BaseSettings` moved** to the separate `pydantic-settings` package.
- **Dependencies pinned to v1:** FastAPI, SQLModel and similar libraries need versions that support Pydantic 2. I couldn't check this because the repo has no other dependencies. `pip check` will show conflicts.
- **Python version:** I did not confirm the minimum supported Python for 2.14.
- **Automated help:** the `bump-pydantic` tool can rewrite much of the rest of a larger codebase. I haven't run it.