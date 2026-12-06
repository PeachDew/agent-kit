Use `mode="before"` on a `field_validator` (Pydantic v2). The validator then receives the raw input, before Pydantic's type coercion.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    price: int

    @field_validator("price", mode="before")
    @classmethod
    def strip_currency(cls, v):
        # v is the raw input (here a str like "$1,200"), not yet an int
        if isinstance(v, str):
            v = v.replace("$", "").replace(",", "")
        return v  # Pydantic then coerces this to int

print(Item(price="$1,200").price)  # 1200
```

Without the `before` validator, `"$1,200"` would fail int parsing. The default mode is `"after"`, where the validator receives the already-coerced value (an `int` here).

Other modes:
- `"wrap"`: you receive the raw value plus a `handler` callable. Call `handler(v)` to run the inner validation, which lets you pre-process, post-process, or catch errors.
- `"plain"`: replaces Pydantic's own validation for that field, so no coercion happens unless you do it.

In Pydantic v1 the equivalent is `@validator("price", pre=True)`.

I wrote this from memory of the Pydantic v2 API and did not run it here.