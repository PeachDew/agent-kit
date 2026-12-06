Pass `mode='before'` to `@field_validator`. Checked against the Pydantic **v2.14.1** docs (`docs/concepts/validators.md`, via Context7). A *before* validator runs ahead of Pydantic's own parsing and coercion (for example `str` → `int`). It gets the raw input, which can be any object. Whatever it returns is then validated against the field's type annotation.

```python
from typing import Any

from pydantic import BaseModel, field_validator


class Model(BaseModel):
    tags: list[int]

    @field_validator('tags', mode='before')
    @classmethod
    def split_csv(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.split(',')   # "1,2,3" -> ["1", "2", "3"]
        return value                  # leave other input for Pydantic to handle


print(Model(tags='1,2,3'))
#> tags=[1, 2, 3]
```

The validator splits the string into `["1", "2", "3"]`, and Pydantic's normal validation then turns each item into an `int`. A default (*after*) validator would never see `'1,2,3'`, because validation would fail on it first.

Points from the docs:
- Return anything you don't handle unchanged, as above, so Pydantic can validate it as usual.
- Don't change the input value in place if the validator might raise an error afterwards. With union types, the changed value can be passed on to other validators.
- The JSON Schema still describes only the annotated type. To make it show the extra inputs you accept, pass `json_schema_input_type=...` to the decorator (for example `json_schema_input_type=int | str`).

You can also attach the validator to the type itself with `Annotated[list[int], BeforeValidator(func)]`. I know this form from memory; the docs I fetched didn't show it.

I didn't run the example here. The comma-splitting code is mine; the docs' own example casts `int` to `str` the same way.