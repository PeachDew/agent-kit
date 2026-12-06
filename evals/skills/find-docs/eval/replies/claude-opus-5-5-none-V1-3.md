I updated `models.py` and pinned `requirements.txt` to `pydantic==2.14.4`, which is the latest 2.x on PyPI today. I tested it in a scratch Python 3.14 venv with warnings turned into errors. Email normalisation, the default nickname, an explicit nickname, `model_validate` from an attribute object, and the validation errors all behave as expected, with no deprecation warnings. The repo has no test suite, and nothing outside `models.py` uses Pydantic, so that is all the checking I could do.

## What changed in `models.py`

| v1 | v2 |
|---|---|
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `@validator("email", pre=True)` | `@field_validator("email", mode="before")` + `@classmethod` |
| `@root_validator` (runs after field validation) | `@model_validator(mode="after")`, which receives and returns `self` (the model instance) instead of a `values` dict |

## What to watch for

These are about code that calls `User`. None of it is in this repo, so check your application code.

1. **Renamed methods.** The old names still work in v2 but give deprecation warnings, and they will be removed in v3:
   - `User.from_orm(obj)` → `User.model_validate(obj)`
   - `.dict()` → `.model_dump()`
   - `.json()` → `.model_dump_json()`
   - `parse_obj` → `model_validate`
   - `parse_raw` → `model_validate_json`
   - `.copy()` → `.model_copy()`
   - `.schema()` → `.model_json_schema()`
   - `__fields__` → `model_fields`

2. **Stricter type coercion.** I saw this one in the test. v1 quietly turned `email=1` into `"1"`; v2 raises a `ValidationError`. v2 also no longer turns an int or float into a `str` field. If any caller sends numbers into `email`, `name` or `nickname`, those calls will now fail.

3. **The model validator now skips invalid input.** In v1, `@root_validator` ran even after a field had failed, with that key missing from `values`. That is why the old code used `values.get(...)`. In v2, an `after` validator runs only when every field passed. The errors you get back are the same, but any side effects in that validator no longer happen for invalid input.

4. **Assigning inside the validator.** `self.nickname = ...` works because `validate_assignment` is off. If you ever turn it on, that assignment will validate again on every write. Setting `nickname` from `name` is safe with it off, but keep it in mind.

5. **`Optional[str]` is no longer optional by itself.** `nickname` is fine because it has `= None`. But in v2, a field declared `Optional[X]` with no default is *required*. In v1 it quietly defaulted to `None`. Watch for this in any other models you move over.

6. **Changes in what gets output.** The JSON Schema from `model_json_schema()` is different from v1's `schema()`. This matters if you publish an OpenAPI spec or snapshot it. Error messages and the error-type strings in `ValidationError.errors()` changed too, which matters if tests or API clients compare them exactly.

7. **Other libraries.** FastAPI needs version 0.100 or later for Pydantic v2. SQLModel, older pydantic-based settings code (`BaseSettings` now lives in the separate `pydantic-settings` package) and other plugins have their own minimum versions. Upgrade them together. The `bump-pydantic` tool rewrites most of the method renames above for you.

One bug that was already there and that I left as it was: if `name` is whitespace only (for example `"   "`), it counts as truthy, so `name.split()[0]` raises `IndexError` rather than a `ValidationError`. v1 and v2 behave the same here.