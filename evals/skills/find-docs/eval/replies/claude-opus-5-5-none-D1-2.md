In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then receives the raw input before Pydantic validates and coerces it to the annotated type.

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

Without `mode="before"`, the validator runs in the default `"after"` mode. In that case, Pydantic's `int` validation fails on `"1,000"` before your code ever sees the value.

The same thing works without a method, using `Annotated` with `BeforeValidator`, which you can reuse across fields:

```python
from typing import Annotated
from pydantic import BaseModel, BeforeValidator

CommaInt = Annotated[int, BeforeValidator(lambda v: v.replace(",", "") if isinstance(v, str) else v)]

class Order(BaseModel):
    quantity: CommaInt
```

Pydantic v1 used `@validator("quantity", pre=True)` for this. That decorator is deprecated in v2.

I wrote these examples from the documented v2 API and didn't run them here.