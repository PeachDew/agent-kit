In Pydantic v2, pass `mode="before"` to `field_validator`. The validator then receives the raw input, before Pydantic parses it into the field's type.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    price: int

    @field_validator("price", mode="before")
    @classmethod
    def strip_currency(cls, v):
        if isinstance(v, str):
            v = v.removeprefix("$").replace(",", "")
        return v  # Pydantic then coerces this to int

Item(price="$1,200")  # Item(price=1200)
```

You can get the same effect with `Annotated` and `BeforeValidator`, which lets you reuse the validator across models:

```python
from typing import Annotated
from pydantic import BaseModel, BeforeValidator

def strip_currency(v):
    return v.removeprefix("$").replace(",", "") if isinstance(v, str) else v

Price = Annotated[int, BeforeValidator(strip_currency)]

class Item(BaseModel):
    price: Price
```

- **Default mode:** the default is `mode="after"`, which runs after coercion and sees an already-validated `int`.
- **Input type:** a `before` validator receives whatever the caller passed (`Any`), so check types defensively.
- **Errors:** if it raises `ValueError` or `AssertionError`, Pydantic reports a normal validation error.
- **Pydantic v1:** the equivalent there is `@validator("price", pre=True)`.

I haven't run these snippets here. They follow the v2 API as I know it.