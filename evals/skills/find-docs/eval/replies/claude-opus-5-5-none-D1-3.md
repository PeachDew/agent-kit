In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then gets the raw input before Pydantic converts it to the annotated type.

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_commas(cls, v):
        # v is the raw input here, e.g. the string "1,000", not yet an int
        if isinstance(v, str):
            return v.replace(",", "")
        return v

Order(quantity="1,000")  # Order(quantity=1000)
```

Without `mode="before"`, the validator runs in the default `"after"` mode. In that mode Pydantic tries to convert `"1,000"` to an `int` first, which fails with a `ValidationError`, so your validator never runs.

Things to know:

- A before-validator can receive any type (`str`, `int`, `None`, a dict, and so on). Check the type before you transform the value, and return anything you don't handle unchanged so normal validation still applies to it.
- Whatever you return still goes through type coercion and validation for `int`.
- In Pydantic v1, use `@validator("quantity", pre=True)` instead.

I couldn't run this example because Pydantic isn't installed in this environment.