Use `mode="before"` on the validator. It receives the raw input, before Pydantic parses or coerces it into the field's type.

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

Without the `before` validator, `int` parsing would reject `"1,000 "`. Here the validator cleans the string first, and Pydantic then coerces `"1000"` to `1000`.

Related points:

- **Modes:** the default, `mode="after"`, runs after coercion and sees the already-typed value. `mode="wrap"` receives a handler and can run code both before and after validation. `mode="plain"` replaces Pydantic's own validation entirely.
- **Annotated style:** you can attach the same behavior to a type with `Annotated[int, BeforeValidator(func)]`, which is useful for reuse across models.
- **Input type:** a `before` validator can get anything (`str`, `None`, `dict`, and so on), so check the type with `isinstance` as above rather than assuming.

I haven't run this example here. It uses the Pydantic v2 API (`field_validator`). In v1 the equivalent is `@validator("quantity", pre=True)`.