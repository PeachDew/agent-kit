In Pydantic v2, pass `mode="before"` to `@field_validator`. Your function then gets the raw input before Pydantic validates or coerces it against the field's type, and whatever it returns goes on to normal validation.

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_commas(cls, v):
        # v is the raw input here: "1,250", not yet an int
        if isinstance(v, str):
            return v.replace(",", "")
        return v  # Pydantic then turns "1250" into 1250

print(Order(quantity="1,250"))  # quantity=1250
```

Without `mode="before"`, the default is `mode="after"`. In that mode, `int` validation of `"1,250"` fails before your validator ever runs.

The modes are:
- **`before`**: runs on the raw input, then Pydantic's type validation runs.
- **`after`** (default): runs on the already-typed value.
- **`wrap`**: takes `(v, handler)`, so you can run code both before and after `handler(v)`.
- **`plain`**: replaces Pydantic's type validation entirely.

You can also attach the validator to the type with `Annotated[int, BeforeValidator(fn)]` from `pydantic.functional_validators`. That's handy for reusing it across fields.

In Pydantic v1, the equivalent was `@validator("quantity", pre=True)`.

I couldn't run the example because Pydantic isn't installed in this environment. The API above is the stable, documented v2 interface.