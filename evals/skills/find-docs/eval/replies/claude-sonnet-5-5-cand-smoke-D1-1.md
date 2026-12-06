Use `mode="before"` on `field_validator` (Pydantic v2). The validator then receives the raw input, before Pydantic validates or coerces it to the field's type.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    tags: list[str]
    price: float

    @field_validator("tags", mode="before")
    @classmethod
    def split_csv(cls, v):
        # v is the raw input, e.g. "a,b,c" (a str), not yet a list
        if isinstance(v, str):
            return [t.strip() for t in v.split(",")]
        return v

    @field_validator("price", mode="before")
    @classmethod
    def strip_currency(cls, v):
        if isinstance(v, str):
            return v.removeprefix("$")
        return v

print(Item(tags="a, b, c", price="$9.99"))
# tags=['a', 'b', 'c'] price=9.99
```

- **Before mode:** the value is untyped (`Any`), so check its type yourself. Pydantic coerces whatever you return afterward, so returning `"9.99"` still becomes `9.99`.
- **After mode (the default):** `mode="after"` runs after coercion, so `v` is already a `list[str]` or `float`.
- **Annotated style:** you can attach the validator to the type instead of using a decorator: `price: Annotated[float, BeforeValidator(fn)]`.
- **Pydantic v1:** the equivalent is `@validator("field", pre=True)`.

I wrote this from memory of the v2 API and didn't run it here.