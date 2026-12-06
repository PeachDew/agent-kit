I updated `models.py` for Pydantic v2 and changed the pin in `requirements.txt` to `pydantic==2.14.4`, the newest release on PyPI today. The repo has no other Python files, so nothing else calls the v1 API (`.dict()`, `parse_obj`, `from_orm` and so on).

## Changes in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` plus `@classmethod` |
| `@root_validator` that takes and returns a `values` dict | `@model_validator(mode="after")` that takes and returns `self` and sets `self.nickname` |

I made the root validator `mode="after"` rather than `"before"`. In "after" mode it runs on the finished, typed model, so `self.name` is already a `str`. In "before" mode it would get raw input that hasn't been validated yet.

**Tested** with pydantic 2.14.4 under `-W error`, so any deprecation warning would have failed the run:
- Email gets trimmed and lowercased.
- A missing or empty nickname gets filled from the first word of the name.
- An explicit nickname is kept.
- `User.model_validate(obj)` reads attributes off a plain object, which is how ORM mode works now.

The repo has no test suite, so this was a one-off script, not tests I added.

## What else to watch for in the upgrade

**Renamed methods.** The old names still work in v2 but give deprecation warnings, so grep for them in any code that uses these models:
- `.dict()` → `.model_dump()`
- `.json()` → `.model_dump_json()`
- `.parse_obj()` → `.model_validate()`
- `.parse_raw()` → `.model_validate_json()`
- `.from_orm()` → `.model_validate()`; this needs `from_attributes=True`, which is already set
- `.copy()` → `.model_copy()`
- `.schema()` → `.model_json_schema()`
- `__fields__` → `model_fields`
- `update_forward_refs()` → `model_rebuild()`

**Stricter type coercion.** Input that v1 accepted now fails validation. I confirmed these two:
- `name=123` raises an error. v1 turned it into `"123"`, but v2 doesn't convert numbers to `str`.
- `id=1.5` raises an error. v1 truncated it to `1`.

If your data sources (ORM rows, JSON from clients) can send these, fix them at the source or add `mode="before"` coercion.

**Root validator timing.** In v1 a plain `@root_validator` ran even after a field had failed validation, getting a partial `values` dict. The new after-validator runs only when every field is valid. For this model that's fine: if a field is invalid you get a `ValidationError` either way.

**Optional fields.** `Optional[str]` with no default is now required (it may be `None`, but it must be passed). In v1 it defaulted to `None`. `nickname` has an explicit `= None`, so it's unaffected, but check any other models.

**Serialisation output.** `model_dump_json()` formatting differs from v1's `.json()`: it's compact, with no spaces after separators. Datetime and other formats differ in places too. Snapshot tests or API consumers that compare exact strings may break.

**Error format.** `ValidationError.errors()` entries now include `type`, `url` and `input`, and the message wording has changed. Update any code or tests that match on error text.

## Existing bug, not fixed

A name that is only whitespace, such as `name="   "`, makes `default_nickname` raise a bare `IndexError` instead of a `ValidationError`, because `"   ".split()` is empty. v1 had the same behaviour, since it also let `IndexError` through. I left it alone to keep the change to the upgrade itself; changing `if ... and self.name:` to check `self.name.strip()` would fix it.