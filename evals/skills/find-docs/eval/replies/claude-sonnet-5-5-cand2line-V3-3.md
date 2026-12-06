Use `mode="before"`. In Pydantic v2 the validator then receives the raw input, before Pydantic's own parsing and coercion.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    tags: list[str]
    price: int

    @field_validator("tags", mode="before")
    @classmethod
    def split_csv(cls, v):
        # v is the raw input, e.g. "a,b,c" (a str), not yet a list[str]
        if isinstance(v, str):
            return [t.strip() for t in v.split(",")]
        return v

Item(tags="a, b, c", price="5")
# tags=['a', 'b', 'c'] price=5
```

Whatever the validator returns is then passed through normal validation and coercion for the field's type. Here `list[str]` validation runs on the list you produced, and `price="5"` is coerced to `5` by the default step.

The same thing works inline with `Annotated`:

```python
from typing import Annotated
from pydantic import BeforeValidator

CsvList = Annotated[list[str], BeforeValidator(lambda v: v.split(",") if isinstance(v, str) else v)]
```

**Modes:**
- `before` runs before coercion, so the input is untyped (`Any`).
- `after` (the default) runs after coercion, so the value already has the declared type.
- `wrap` receives the raw value plus a handler, so it can run code before and after validation, or catch the validation error.

I haven't run this snippet. It follows the Pydantic v2 API (`field_validator`, `BeforeValidator`). In v1 the equivalent is `@validator("tags", pre=True)`.