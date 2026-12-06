Use `mode="before"` on the validator. It then receives the raw input, before Pydantic's type validation and coercion run.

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

Without `mode="before"`, the default `"after"` mode runs once `price` is already an `int`. Here `"$1,200"` would fail coercion before your code ran.

Notes:
- A `before` validator gets whatever the caller passed (`Any`), so check types as above rather than assuming `str`.
- Whatever it returns is then passed into normal coercion and validation.
- With the `Annotated` style, use `BeforeValidator`:

  ```python
  from typing import Annotated
  from pydantic import BaseModel, BeforeValidator

  def strip_currency(v):
      return v.removeprefix("$").replace(",", "") if isinstance(v, str) else v

  class Item(BaseModel):
      price: Annotated[int, BeforeValidator(strip_currency)]
  ```

I haven't run these snippets here. The API is Pydantic v2 (`field_validator` and `BeforeValidator` don't exist in v1, where you'd use `@validator(pre=True)`).