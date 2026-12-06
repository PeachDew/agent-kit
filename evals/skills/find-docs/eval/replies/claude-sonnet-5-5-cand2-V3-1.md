Use `mode="before"` on a `field_validator`. It then receives the raw input, before Pydantic validates or coerces it to the field's type.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    price: int

    @field_validator("price", mode="before")
    @classmethod
    def strip_currency(cls, v):
        # v is the raw input, e.g. "$12", not yet an int
        if isinstance(v, str):
            return v.lstrip("$")
        return v

print(Item(price="$12"))  # price=12
```

Without the `before` validator, `"$12"` would fail `int` validation. Here the validator turns it into `"12"`, and Pydantic then coerces that to `12`.

Notes:

- The default mode is `"after"`, which runs after coercion and receives the already-typed value.
- `mode="before"` validators must handle any input type, since `v` can be anything the caller passed. Check types before operating on it.
- With `Annotated`, the equivalent is `BeforeValidator`: `price: Annotated[int, BeforeValidator(func)]`.
- `mode="wrap"` also exists. It receives a handler you call to run the inner validation, so you can run code both before and after it.

I wrote this from my knowledge of the Pydantic v2 API and did not run it here.