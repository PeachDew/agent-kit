I updated `models.py` and pinned `requirements.txt` to `pydantic==2.14.4`, which is the newest release on PyPI today. I installed 2.14.4 in a scratch venv and ran the new model with deprecation warnings turned into errors. Email normalisation, the nickname default (including when nickname is `""`), building from an object's attributes, and the `ValidationError` on bad input all work.

## What changed in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` plus `@classmethod` |
| `@root_validator` on a `values` dict | `@model_validator(mode="after")`, which gets `self` and must return `self` |

**One behaviour difference:** in v1, `@root_validator` ran even when a field had already failed validation, which is why the old code used `values.get(...)`. In v2, an `after` model validator runs only when every field passed. With your current logic you get the same errors either way.

## What else to watch for

The repo has only `models.py`, so I couldn't search the code that calls these models. Check the following in that code.

**Renamed methods.** The old names still work but print `PydanticDeprecatedSince20` warnings (I confirmed this for `.dict()`), and they're scheduled for removal in v3:
- `User.from_orm(obj)` → `User.model_validate(obj)`. The old `from_orm` existed because of `orm_mode`, so ORM code is likely to use it.
- `.dict()` → `.model_dump()`, `.json()` → `.model_dump_json()`
- `.parse_obj()` → `.model_validate()`, `.parse_raw()` → `.model_validate_json()`
- `.copy()` → `.model_copy()`, `.schema()` → `.model_json_schema()`, `.update_forward_refs()` → `.model_rebuild()`

**Stricter type coercion.** I tested both of these:
- `email=123` now fails ("Input should be a valid string"). v1 silently converted it to `"123"`.
- `id=1.5` now fails. v1 truncated it to `1`. `id="7"` is still accepted.

If any of your inputs relied on that coercion, those calls will now raise `ValidationError`.

**Things I didn't test, from the v2 migration guide:**
- Pydantic v2 no longer treats `Optional[X]` without a default as optional: it's required but can be `None`. Your `nickname` has `= None`, so it's unaffected, but check any other models.
- If the app uses FastAPI, it needs version 0.100 or later for Pydantic v2.
- JSON output format changed in a few places, such as datetimes and `Decimal`.
- Error locations and messages changed, so tests that assert on exact error text will fail.
- Rewriting the rest of the code by hand is optional: the `bump-pydantic` tool rewrites most of these patterns automatically.

**Unrelated to the upgrade:** a name that is only whitespace, such as `"   "`, makes `default_nickname` raise `IndexError` instead of a `ValidationError`. v1 behaves the same way. I left it unchanged.