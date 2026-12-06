In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then gets the raw input before Pydantic parses or coerces it to the field's type:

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

Without `mode="before"`, the validator defaults to `mode="after"`. Pydantic would try to coerce `"1,000"` to `int` first and raise a `ValidationError` before your code ran.

A before validator can receive any type (a string, a number, `None`, and so on), so check the type before changing the value and pass through anything you don't handle. Whatever it returns then goes through normal type validation.

You can also attach the validator through the type annotation with `BeforeValidator`, which lets you reuse it across fields:

```python
from typing import Annotated
from pydantic import BaseModel, BeforeValidator

def strip_commas(v):
    return v.replace(",", "") if isinstance(v, str) else v

CommaInt = Annotated[int, BeforeValidator(strip_commas)]

class Order(BaseModel):
    quantity: CommaInt
```

In Pydantic v1 the equivalent was `@validator("quantity", pre=True)`.

I couldn't run these examples because Pydantic isn't installed in this environment. They use the documented v2 API.