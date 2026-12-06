Use `mode="before"` on `@field_validator` (Pydantic v2). The default mode is `"after"`, which runs once the value has been validated and coerced to the annotated type.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    price: int
    tags: list[str]

    @field_validator("price", mode="before")
    @classmethod
    def strip_currency(cls, v):
        # v is the raw input, not yet coerced to int
        if isinstance(v, str):
            return v.removeprefix("$").replace(",", "")
        return v

    @field_validator("tags", mode="before")
    @classmethod
    def split_csv(cls, v):
        if isinstance(v, str):
            return [t.strip() for t in v.split(",")]
        return v

Item(price="$1,200", tags="a, b, c")
# Item(price=1200, tags=['a', 'b', 'c'])
```

- **Input type:** a `before` validator receives the raw input, so `v` can be any type. Check it with `isinstance` rather than assuming the annotated type.
- **After the validator:** whatever you return is passed on to Pydantic's normal validation and coercion, so `"1200"` still becomes `1200`.
- **Annotated style:** you can also attach it to the type with `Annotated[int, BeforeValidator(func)]`, which is useful for reusable types.
- **Pydantic v1:** the equivalent was `@validator("price", pre=True)`.

I wrote this from memory and did not run it here.