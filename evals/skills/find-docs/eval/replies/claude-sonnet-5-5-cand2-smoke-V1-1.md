I rewrote `models.py` for Pydantic 2. I ran it against 2.14.4 in a throwaway venv, and it behaves as before. Email is stripped and lowercased, the nickname defaults to the first word of the name, and `User.model_validate` works on a plain object. I did not change `requirements.txt`, which still pins `pydantic==1.10.13`. I also have no tests or other code to run, since `models.py` and `requirements.txt` are the only files in the repo.

**Changes in `models.py`**
- `class Config: orm_mode = True` became `model_config = ConfigDict(from_attributes=True)`.
- `@validator("email", pre=True)` became `@field_validator("email", mode="before")`, with `@classmethod` added below it. Pydantic 2 wants that decorator order.
- `@root_validator` became `@model_validator(mode="after")`. It is now an instance method that mutates `self` and returns it, not a function that takes and returns a `values` dict.

**One behavior difference.** A v1 `@root_validator` without `skip_on_failure=True` still ran when field validation had failed, and `values` was then missing the failed fields. A v2 `mode="after"` validator runs only when every field validated. Here that is harmless, and the `values.get(...)` guards are no longer needed.

**What else to watch for in the upgrade**
- **Other code in the project.** Only `models.py` is in this repo, so I couldn't check callers. These v1 methods still work in v2 but emit deprecation warnings:
  - `.dict()` → `.model_dump()`
  - `.json()` → `.model_dump_json()`
  - `.parse_obj()` → `.model_validate()`
  - `.from_orm()` → `.model_validate()` with `from_attributes`
  - `.copy()` → `.model_copy()`
  - `.schema()` → `.model_json_schema()`
- **Optional fields.** `Optional[X]` with no default is now required in v2, though it can be `None`. In v1 it implied `= None`. Here `nickname` already has an explicit default, so it's unaffected. Check other models in your project.
- **Stricter coercion.** `str` no longer accepts `int` (`1` is no longer turned into `"1"`). Also, `int` rejects floats with a fractional part. Test any input that depended on loose coercion, such as form or query data.
- **Error output.** `ValidationError.errors()` messages and `type` codes changed, and each error now carries a `url` field. Tests or API clients that match on error text will break.
- **`BaseSettings`.** It moved to the separate `pydantic-settings` package.
- **`__root__` models.** They became `RootModel`.
- **Third-party packages.** FastAPI, SQLModel and similar packages pin Pydantic versions, so check their compatibility first. Pydantic's `bump-pydantic` tool can automate many of the mechanical changes above.

To finish the upgrade, change the pin in `requirements.txt` to a 2.x version. Say if you want me to do that.