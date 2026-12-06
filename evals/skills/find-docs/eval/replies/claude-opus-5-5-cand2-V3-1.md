In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then gets the raw input, before Pydantic parses or coerces it to the annotated type:

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_commas(cls, v):
        # v is the raw input here, e.g. the string "1,000"
        if isinstance(v, str):
            return v.replace(",", "")
        return v  # Pydantic then coerces the return value to int

print(Order(quantity="1,000"))  # quantity=1000
```

Without `mode="before"`, the default is `mode="after"`. Pydantic would try to coerce `"1,000"` to `int` first, fail, and raise a `ValidationError` before your validator ran.

The `mode` options:
- `"before"`: runs on the raw input, before type validation. The input can be any type, so check it with `isinstance`.
- `"after"` (default): runs on the value after it has been coerced to the annotated type.
- `"wrap"`: takes the value plus a `handler`. You call `handler(v)` to run the standard validation, so you can add logic both before and after it.
- `"plain"`: replaces Pydantic's validation for that field entirely.

You can do the same thing on the type annotation with `Annotated[int, BeforeValidator(func)]` (import `BeforeValidator` from `pydantic`). That lets you reuse the validator across fields and models.

In Pydantic v1, the equivalent was `@validator("quantity", pre=True)`.

I couldn't run this example because Pydantic isn't installed here. The API above is the stable v2 interface.