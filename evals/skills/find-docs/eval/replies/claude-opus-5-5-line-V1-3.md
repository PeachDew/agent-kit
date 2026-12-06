I updated `models.py` for Pydantic 2 and pinned `requirements.txt` to `pydantic==2.14.4`, the latest release on PyPI today. I tested it in a throwaway venv with warnings turned into errors, so any v1 deprecation warning would have failed the run. The test runs I tried:

- `email` is lowercased and stripped.
- `nickname` defaults to the first word of `name`.
- An explicit `nickname` is kept.
- Validating from a plain object works.

## What changed in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` + `@classmethod` |
| `@root_validator` working on a `values` dict | `@model_validator(mode="after")` working on `self` and returning `self` |

There is one difference in the `nickname` default. In v1, a bare `@root_validator` ran even when field validation had failed, and it was given a partial `values` dict. That's why the old code used `values.get(...)`. In v2, an `after` model validator runs only when every field is valid, so it can read `self.name` directly.

## What else to watch for

You'll need to make these changes in the code that calls these models. No other code in this repo uses Pydantic, so I couldn't check them here.

1. **Renamed methods.** The v1 names still work but emit a `PydanticDeprecatedSince20` warning, and they will be removed in v3.
   - `.dict()` → `.model_dump()`
   - `.json()` → `.model_dump_json()`
   - `.copy()` → `.model_copy()`
   - `parse_obj` → `model_validate`
   - `parse_raw` → `model_validate_json`
   - `from_orm(x)` → `model_validate(x)` (works because `from_attributes=True` is set on the model)
   - `.schema()` → `.model_json_schema()`
   - `update_forward_refs` → `model_rebuild`
   - `__fields__` → `model_fields`
2. **Stricter type coercion.** v1 converted values quietly; v2 rejects them. I confirmed both cases:
   - `email=123` used to become `"123"` and is now a `string_type` error.
   - `id="1.5"` is now an `int_parsing` error, where v1 truncated it to 1.
   - If any caller sends numbers where strings are expected, it will now get a `ValidationError`.
3. **`Optional` no longer means "has a default".** `Optional[X]` without `= None` is now a required field that accepts `None`. `nickname` already has `= None`, so this model is fine, but check other models.
4. **Changed `ValidationError` contents.** The type strings now look like `string_type`, not v1's `type_error.str`, and messages are worded differently. Tests or API responses that compare error output exactly will break.
5. **Changed JSON Schema output.** For example, `Optional` fields now come out as `anyOf: [..., {"type": "null"}]`. This matters if you generate OpenAPI specs or client code from the schema.
6. **Dependent libraries.** FastAPI needs ≥0.100, and SQLModel and other Pydantic-based libraries need v2-compatible versions. `BaseSettings` moved to a separate `pydantic-settings` package.
7. **Automated migration.** The `bump-pydantic` tool rewrites most of the patterns above across a codebase. Review what it produces, because it doesn't handle every validator.

One problem I noticed but didn't fix, because the v1 code has it too: a `name` made only of whitespace (e.g. `"   "`) makes `default_nickname` raise `IndexError` from `.split()[0]`. Pydantic doesn't turn that into a `ValidationError`, so it reaches the caller as a raw exception.