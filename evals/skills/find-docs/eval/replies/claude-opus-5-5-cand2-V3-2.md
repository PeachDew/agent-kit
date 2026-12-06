In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then receives the raw input before Pydantic parses it into the annotated type, so the value can be any type (a string, `None`, a dict, and so on).

```python
from typing import Any
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_commas(cls, v: Any) -> Any:
        # v is the raw input, e.g. "1,200", not yet an int
        if isinstance(v, str):
            return v.replace(",", "")
        return v

print(Order(quantity="1,200"))  # quantity=1200
```

Without `mode="before"`, the default is `mode="after"`. Pydantic would try to coerce `"1,200"` to `int` first and raise a `ValidationError` before your function ran.

For a reusable validator, you can attach the same logic to the type with `Annotated` and `BeforeValidator`:

```python
from typing import Annotated
from pydantic import BaseModel, BeforeValidator

CommaInt = Annotated[int, BeforeValidator(lambda v: v.replace(",", "") if isinstance(v, str) else v)]

class Order(BaseModel):
    quantity: CommaInt
```

In Pydantic v1, the equivalent was `@validator("quantity", pre=True)`. It's deprecated in v2.

I wrote these examples from knowledge of the v2 API and didn't run them in this session.