I updated `models.py` for Pydantic v2 and tested it in a throwaway venv against the latest release, **2.14.4**. With deprecation warnings turned into errors:
- Email is still normalised.
- The nickname is still filled from the first word of `name`, and an explicit nickname is kept.
- `User.model_validate(obj)` works on an object with attributes, which is the v2 replacement for ORM mode.
- No warnings were raised.

`requirements.txt` still pins `pydantic==1.10.13`, so you'll need to bump that. I didn't change it.

## What changed in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` plus `@classmethod` |
| `@root_validator` working on a `values` dict | `@model_validator(mode="after")` working on `self` (the model is already built) |

## What to watch for in the rest of the upgrade

Nothing else in this repo uses Pydantic today, so these apply to code that calls `User` elsewhere, or that you add later.

1. **Renamed methods.** The v1 names still work in v2 but give a `PydanticDeprecatedSince20` warning, and will be removed in v3:
   - `.dict()` → `.model_dump()`
   - `.json()` → `.model_dump_json()`
   - `parse_obj` → `model_validate`
   - `parse_raw` → `model_validate_json`
   - `from_orm` → `model_validate` (works because of `from_attributes`)
   - `.copy()` → `.model_copy()`
   - `.schema()` → `.model_json_schema()`
   - `__fields__` → `model_fields`
   - `update_forward_refs` → `model_rebuild`
2. **Less type coercion.** v2 no longer turns numbers into strings for `str` fields. `User(email=1, ...)` used to give `email='1'` and now raises a `ValidationError`; my test confirmed the error. Check any callers that pass numeric IDs or similar values into `email` or `name`.
3. **When the model validator runs.** In v1, `@root_validator` ran even after a field had failed validation, getting a `values` dict with that field missing. A `mode="after"` validator only runs once every field is valid. For `User` the result is the same, since a field failure still raises a `ValidationError`, but keep this in mind if you port validators that rely on partial data.
4. **`Optional` no longer means "not required".** In v2, `Optional[X]` with no default is a required field that accepts `None`. `nickname` has `= None`, so it is unaffected, but check any other models you port.
5. **Error format.** `ValidationError.errors()` entries now have different shapes and messages (new `type` strings, plus `url` and `input` keys). Tests or API responses that check exact error text will need updating.
6. **Mutating `self` in an after-validator.** This works because `validate_assignment` is off. If you turn it on later, `self.nickname = ...` inside the validator will trigger validation again.
7. **Migration tool.** The `bump-pydantic` codemod can rewrite much of item 1 automatically in a larger codebase. I haven't run it here, because nothing in this repo needed it.