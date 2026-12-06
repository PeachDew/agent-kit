Use `mode="before"` on a `field_validator` (Pydantic v2). The validator then receives the raw input, before Pydantic's type validation and coercion run.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    price: int

    @field_validator("price", mode="before")
    @classmethod
    def strip_currency(cls, v):
        # v is the raw input, e.g. "$12" (a str), not yet an int
        if isinstance(v, str):
            return v.lstrip("$").replace(",", "")
        return v

print(Item(price="$1,200"))  # price=1200
```

The flow is:

1. The `before` validator gets `"$1,200"` and returns `"1200"`.
2. Pydantic then coerces `"1200"` to `int` (`1200`).

Without `mode="before"` (the default is `"after"`), the validator would run after coercion. `"$1,200"` would fail `int` parsing first and the validator would never run.

Other modes:
- `"after"`: runs after validation, and receives the already-typed value.
- `"wrap"`: receives the raw value plus a `handler` callable. You decide when to call the standard validation, so you can run code before and after it, or catch its errors.
- `"plain"`: replaces the standard validation entirely.

In Pydantic v1, the equivalent is `@validator("price", pre=True)`.

Since the input is raw, a `before` validator must handle any type, which is why the example checks `isinstance` and passes other values through unchanged. I didn't run this example here.