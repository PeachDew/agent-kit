Use `mode="before"` on `field_validator` (Pydantic v2). The validator then receives the raw input, before Pydantic validates or coerces it to the field's type.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    price: int

    @field_validator("price", mode="before")
    @classmethod
    def strip_currency(cls, v):
        if isinstance(v, str):
            return v.removeprefix("$").replace(",", "")
        return v

print(Item(price="$1,200"))  # price=1200
```

Here `"$1,200"` would fail `int` validation on its own. The before-validator cleans it to `"1200"`, and Pydantic then coerces that to `1200`.

The same thing works per type with `Annotated`:

```python
from typing import Annotated
from pydantic import BeforeValidator

Price = Annotated[int, BeforeValidator(lambda v: v.lstrip("$") if isinstance(v, str) else v)]
```

The default mode is `"after"`, which runs after coercion and receives the already-typed value. In a before-validator, `v` can be any type the caller passed, so check it with `isinstance` rather than assuming `str`.

I wrote this from memory of the v2 API and didn't run it here. In v1 the equivalent is `@validator("price", pre=True)`.