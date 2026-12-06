Use `mode="before"` on `field_validator`. The validator then receives the raw input, before Pydantic coerces it to the field's type. This is Pydantic v2.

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

Flow: the raw value goes to the `before` validator, then Pydantic's `int` coercion (`"1000"` becomes `1000`), then any `mode="after"` validators. Without the `before` step, `int("1,000 ")` would fail with a validation error.

Notes:
- The default mode is `"after"`, which receives the already-coerced value.
- In a `before` validator the input type is unknown (`Any`), so check it with `isinstance` as above.
- Alternative: annotate the type, e.g. `Annotated[int, BeforeValidator(func)]`. This is useful when you want to reuse the logic across several fields or models.
- In Pydantic v1, the equivalent is `@validator("quantity", pre=True)`.

I haven't run this example here. It follows the documented v2 API.