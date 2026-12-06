In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then gets the raw input before Pydantic coerces it to the annotated type:

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_units(cls, v):
        # v is the raw input here, before it is coerced to int
        if isinstance(v, str):
            return v.removesuffix(" pcs").strip()
        return v

print(Order(quantity="12 pcs"))  # quantity=12
print(Order(quantity=5))         # quantity=5
```

I ran this with Pydantic 2.14.4 and got the output shown in the comments. Without `mode="before"`, the validator would run in the default `"after"` mode. By then, int coercion of `"12 pcs"` has already failed, so the validator never runs.

Notes:
- Because a before-validator sees raw data, `v` can be any type. Check its type, and return anything you don't handle unchanged so normal validation can deal with it.
- You can also attach the validator to the type with `Annotated`:
  ```python
  from typing import Annotated
  from pydantic import BeforeValidator

  Qty = Annotated[int, BeforeValidator(lambda v: v.removesuffix(" pcs") if isinstance(v, str) else v)]
  ```
- In Pydantic v1, the equivalent is `@validator("quantity", pre=True)`.