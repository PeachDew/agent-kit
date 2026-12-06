In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then gets the raw input before Pydantic validates it or converts it to the annotated type.

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_commas(cls, v):
        # v is the raw input: here the string "1,000", not yet an int
        if isinstance(v, str):
            return v.replace(",", "")
        return v

print(Order(quantity="1,000"))  # quantity=1000
print(Order(quantity=5))        # quantity=5
```

I ran this with Pydantic 2.14.4 and it printed the outputs shown in the comments. Without the validator, `"1,000"` fails, because the `int` parser won't accept a comma. The validator removes the comma first, and then the normal `int` coercion turns `"1000"` into `1000`.

- **Input type:** a `before` validator can receive any type the caller passes, so check the type before working on it (the `isinstance` check above).
- **Other modes:**
  - The default is `mode="after"`. It runs after coercion, so the value is already an `int`.
  - `mode="wrap"` gives you the raw value plus a handler to call the normal validation, so you can run code both before and after it.
  - `mode="plain"` replaces Pydantic's own validation entirely.
- **Pydantic v1:** the old equivalent was `@validator("quantity", pre=True)`. It's deprecated in v2.