Use `mode="before"`. The validator then receives the raw input, before Pydantic validates or coerces it to the field's type.

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_and_clean(cls, v):
        # v is the raw input, e.g. "1,000 " (a str), not yet an int
        if isinstance(v, str):
            return v.replace(",", "").strip()
        return v

print(Order(quantity="1,000 "))  # quantity=1000
```

Without the `before` validator, `int` validation would reject `"1,000 "`. Here the validator cleans the string first, and Pydantic then coerces `"1000"` to `1000`.

The default is `mode="after"`, which runs after coercion, so `v` is already an `int`. Two other modes exist:
- `mode="wrap"` receives the raw value plus a `handler` callable. You can run code before and after the inner validation, or catch its errors.
- `mode="plain"` replaces the built-in validation entirely, so no coercion happens unless you do it yourself.

You can also attach the same logic to the type with `Annotated`, which is useful for reuse across models:

```python
from typing import Annotated
from pydantic import BeforeValidator

CleanInt = Annotated[int, BeforeValidator(lambda v: v.replace(",", "").strip() if isinstance(v, str) else v)]

class Order(BaseModel):
    quantity: CleanInt
```

This is the Pydantic v2 API (`field_validator`). In v1 the equivalent was `@validator("quantity", pre=True)`. I answered from memory and did not check the current docs in this session.