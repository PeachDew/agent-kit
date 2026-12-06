I've finished the edits and I'm wrapping up with a summary.

## Changes

`models.py`:
- `class Config: orm_mode = True` is now `model_config = ConfigDict(from_attributes=True)`.
- `@validator("email", pre=True)` is now `@field_validator("email", mode="before")` with `@classmethod`.
- `@root_validator` (post) is now `@model_validator(mode="after")`. It is an instance method that sets `self.nickname` and returns `self`.

`requirements.txt` is now `pydantic==2.14.4`, the latest on PyPI today.

I installed 2.14.4 in a throwaway venv and checked two things. Validating an attribute-style object normalised the email (`" A@B.COM "` became `a@b.com`) and defaulted `nickname` to `Ann`. An explicit nickname was kept. I did not run any test suite because the repo has none.

## What to watch for elsewhere

This repo only has `models.py`, so I can't see your callers. These are the usual breakages outside the model definitions:

- **Renamed methods:** `.dict()`, `.json()`, `.parse_obj()`, `.from_orm()`, `.copy()` and `.schema()` still work but emit deprecation warnings. Their replacements are `model_dump()`, `model_dump_json()`, `model_validate()`, `model_validate()` (with `from_attributes=True`), `model_copy()` and `model_json_schema()`.
- **Optional fields:** `Optional[X]` with no default is now required in v2. Here `nickname` has a default of `None`, so it is unaffected.
- **Coercion is stricter:** v2 no longer converts some types silently. For example, an int is not coerced to `str`, and `float` to `int` only works when there is no fractional part.
- **Validator behaviour:** `values` and `each_item` are gone. A field validator that needs earlier fields takes `info: ValidationInfo` and reads `info.data`.
- **Validators and defaults:** validators no longer run on defaults unless `validate_default=True` is set.
- **Settings:** `BaseSettings` moved to the separate `pydantic-settings` package.
- **Error messages:** `ValidationError` text, `.errors()` output and error `type` strings changed. Tests or API clients that match on them will break.
- **Generated JSON schema:** the output differs in places (for example `Optional` is now `anyOf` with `null`). Check any OpenAPI or client code generated from it.
- **Dependencies:** FastAPI, SQLModel and other libraries that use pydantic need versions that support v2.
- **Python version:** v2.14 requires a newer Python than 1.10 did. I didn't check the exact minimum, so look at the package metadata.

To find the call sites, run your tests with `-W error::DeprecationWarning`. You can also run `bump-pydantic`, the official codemod, over the rest of the codebase.