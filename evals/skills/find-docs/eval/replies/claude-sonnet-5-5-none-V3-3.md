Use `mode="before"` on the validator. It receives the raw input, before Pydantic validates or coerces it to the field's type.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    price: int

    @field_validator("price", mode="before")
    @classmethod
    def strip_currency(cls, v):
        if isinstance(v, str):
            return v.removeprefix("$").replace(",", "")
        return v

print(Item(price="$1,200"))  # price=1200
```

Here the `before` validator turns `"$1,200"` into `"1200"`. Pydantic then coerces that string to `int`. Without it, validation would fail because `"$1,200"` isn't a valid int.

Differences between modes:
- `mode="before"`: runs first and gets the raw value, which could be any type. Check types defensively.
- `mode="after"` (the default): runs after coercion and gets the already-typed value.
- `mode="wrap"`: gets the raw value plus a `handler` callable, so you can run code both before and after the standard validation, or catch its errors.

The same `mode` argument works on `model_validator`. A `before` model validator receives the raw input, usually a dict, before any field is validated.

I haven't run this example here. It follows the Pydantic v2 API (`field_validator`). In v1, the equivalent is `@validator("price", pre=True)`.