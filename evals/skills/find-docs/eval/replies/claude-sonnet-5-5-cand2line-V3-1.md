Use `mode="before"` on `field_validator`. The validator then receives the raw input, before Pydantic's type coercion.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    tags: list[str]
    price: int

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

Item(tags="a, b, c", price="$42")
# Item(tags=['a', 'b', 'c'], price=42)
```

- **Input type:** a before validator sees whatever the caller passed, so annotate it as `Any` and check types yourself.
- **Output:** what you return is then coerced and validated against the field's annotation (`"42"` becomes `42` above).
- **Default mode:** `mode="after"` is the default. It runs after coercion, so it gets the already-typed value.
- **Annotated style:** you can also write `Annotated[int, BeforeValidator(func)]`, which attaches the validator to the type and makes it reusable across models.

This is the Pydantic v2 API, from memory. I didn't run the example. In v1 the equivalent was `@validator("x", pre=True)`.