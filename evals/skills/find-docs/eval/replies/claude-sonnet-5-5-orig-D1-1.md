Use `mode="before"` in Pydantic v2's `field_validator`. The validator then receives the raw input, before Pydantic validates or coerces it to the field's type.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    tags: list[str]
    price: float

    @field_validator("tags", mode="before")
    @classmethod
    def split_csv(cls, v):
        # v is the raw input, not yet a list[str]
        if isinstance(v, str):
            return [t.strip() for t in v.split(",")]
        return v

    @field_validator("price", mode="before")
    @classmethod
    def strip_currency(cls, v):
        if isinstance(v, str):
            return v.lstrip("$")
        return v

Item(tags="a, b, c", price="$9.99")
# Item(tags=['a', 'b', 'c'], price=9.99)
```

- **`before`:** runs on the raw value, and its return value is then passed to normal type validation. Check `isinstance` first, because `v` can be any type.
- **`after`** (the default): runs on the already-coerced value, so `v` has the declared type.
- **`wrap`:** receives the raw value plus a `handler` callable that runs the inner validation, so you can run code both before and after it.
- **v1:** the equivalent is `@validator("field", pre=True)`.

I wrote this from my knowledge of the Pydantic v2 API and did not run it here.