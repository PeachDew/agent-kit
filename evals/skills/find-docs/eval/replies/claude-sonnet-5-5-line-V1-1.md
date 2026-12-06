I updated `models.py` and pinned `pydantic==2.14.4` in `requirements.txt`. 2.14.4 is the latest release on PyPI today. In a fresh venv with warnings turned into errors, the model loaded without deprecation warnings. It built from an ORM-style object, stripped and lowercased the email, filled the default nickname, and raised `ValidationError` on a bad `id`. That was a small smoke test, not a full test suite.

**Changes in `models.py`**
- `class Config: orm_mode = True` became `model_config = ConfigDict(from_attributes=True)`.
- `@validator("email", pre=True)` became `@field_validator("email", mode="before")`. It also needs `@classmethod` underneath.
- `@root_validator` became `@model_validator(mode="after")`. It now receives the model instance (`self`), not a `values` dict, and it must return `self`.

**One behaviour difference in the root validator**
- v1 `@root_validator` without `skip_on_failure=True` ran even when field validation had failed, so `values` could be missing keys.
- v2 `mode="after"` runs only when all fields validated. Your `.get()` guards are no longer needed for that case, but they do no harm.

**Other things to check, since only `models.py` is in this repo**
- **Method renames** (the old names still work but emit deprecation warnings):
  - `.dict()` is now `.model_dump()`
  - `.json()` is now `.model_dump_json()`
  - `.parse_obj()` is now `.model_validate()`
  - `.from_orm()` is now `.model_validate()` (with `from_attributes=True`)
  - `.copy()` is now `.model_copy()`
  - `.schema()` is now `.model_json_schema()`
- **`Optional[X]` no longer implies a default.** In v2 a field like `x: Optional[int]` is required but may be `None`. Here `nickname` has an explicit `= None`, so it is fine. Check other models.
- **Stricter coercion.** v2 no longer converts some values silently. For example, `float` to `int` with a fractional part is rejected, and `int` to `str` is rejected. Numeric strings to `int` still work.
- **Error output.** `ValidationError.errors()` has different `type` strings and messages, and includes a `url` key. Anything that asserts on error text or parses it will need updating.
- **`pydantic.v1` shim.** If a dependency still needs v1 (FastAPI older than 0.100, SQLModel, and so on), it will break or need upgrading. `from pydantic.v1 import ...` is the temporary workaround.
- **`BaseSettings`** moved to the separate `pydantic-settings` package.
- **Config key renames.** `allow_population_by_field_name` is now `populate_by_name`, `schema_extra` is now `json_schema_extra`, and `allow_mutation` is now `frozen`.
- **Python version.** Current 2.x needs Python 3.9 or newer. I did not check which version your deployment targets.

The official migration guide covers the rest. The `bump-pydantic` tool can automate many of the renames in other files.