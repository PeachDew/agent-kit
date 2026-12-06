I updated `models.py` for Pydantic 2 and bumped `requirements.txt` to `pydantic==2.14.4`, the latest 2.x on PyPI today. I installed it in a scratch venv and checked two cases. A model built from an ORM-style object with a padded, uppercase email and no nickname gave a lowercased email and the nickname `Ann`. A model with an explicit nickname kept it. I did not run any other tests, because the repo has none.

## Changes in `models.py`
- `class Config: orm_mode = True` is now `model_config = ConfigDict(from_attributes=True)`.
- `@validator("email", pre=True)` is now `@field_validator("email", mode="before")` with `@classmethod`.
- `@root_validator` (post) is now `@model_validator(mode="after")`. It is an instance method that returns `self` and reads attributes instead of a `values` dict.

## What to watch for elsewhere
Only `models.py` and `requirements.txt` are in this repo, so these come from general knowledge of the v1 to v2 changes. I have not checked them against your calling code.

- **Renamed methods.** These still work but emit deprecation warnings.
  - `.dict()` is now `.model_dump()`.
  - `.json()` is now `.model_dump_json()`.
  - `.parse_obj()` is now `.model_validate()`.
  - `.from_orm()` is now `.model_validate()`, which needs `from_attributes=True`.
  - `.copy()` is now `.model_copy()`.
  - `.schema()` is now `.model_json_schema()`.
- **`Optional` fields.** In v2, `Optional[X]` with no default is required but nullable. In v1 it was implicitly optional. Here `nickname` has an explicit `= None`, so it is unaffected. Check any other models that rely on the old behavior.
- **Stricter coercion.** v2 no longer converts some values silently. For example, `int` fields reject `"1.5"` and floats with a fractional part, and `str` fields reject ints. If your inputs are loose (query strings, CSV, JSON from other services), run realistic samples through the models.
- **Error output.** `ValidationError.errors()` has a different shape and different message text, and it now includes `type` and `url`. Tests or API responses that match on error strings will break.
- **Validator semantics.**
  - A post root validator that ran after failed field validation could see missing keys in v1. An `after` validator in v2 only runs when the fields validated.
  - Validators no longer take `values`, `field`, or `config` arguments. They use `info: ValidationInfo` instead.
  - `each_item` is gone. Put constraints inside the type, for example `list[Annotated[str, ...]]`.
- **Other config renames.** These apply if other models use them.
  - `allow_population_by_field_name` is now `populate_by_name`.
  - `schema_extra` is now `json_schema_extra`.
  - `allow_mutation` is now `frozen`.
- **Moved or removed.** `BaseSettings` moved to the separate `pydantic-settings` package. `pydantic.generics.GenericModel` is gone, and plain `BaseModel` with `Generic` replaces it. `constr`, `conint` and similar still work but are discouraged in favor of `Annotated` with `Field`.
- **Dependencies.** FastAPI, SQLModel, and other libraries that pin or integrate with Pydantic need versions that support v2. Pydantic 2 also requires `pydantic-core` and `typing_extensions`, and `models.py` now imports `typing_extensions` directly. Add it to your requirements if it isn't pulled in transitively.
- **Automated migration.** `bump-pydantic` can find the call sites outside `models.py`. Review its output rather than applying it blindly.