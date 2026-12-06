In Pydantic v2, pass `mode='before'` to `@field_validator`. The validator then gets the raw input before Pydantic parses it into the annotated type:

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator('quantity', mode='before')
    @classmethod
    def strip_units(cls, v):
        # v is the raw input: str, int, whatever the caller passed
        if isinstance(v, str):
            return v.removesuffix(' pcs').strip()
        return v

print(Order(quantity='12 pcs'))  # quantity=12
print(Order(quantity=5))         # quantity=5
```

I ran this with Pydantic 2.14.4 and got the output shown in the comments. Without `mode='before'`, `'12 pcs'` fails `int` validation before your function is called. The default is `mode='after'`, which only sees the value after it has been coerced.

Points to know:

- **The input can be any type.** It hasn't been checked yet, so test it with `isinstance` (or similar) and return anything you don't handle unchanged.
- **Coercion still runs on your result.** Whatever the validator returns then goes through normal `int` validation. In the example, returning `'12'` is fine because Pydantic converts it to `12`.
- **Reusable form:** `quantity: Annotated[int, BeforeValidator(strip_units_fn)]`, using `from pydantic import BeforeValidator` and `from typing import Annotated`. This does the same thing without a method on the model.
- **Pydantic v1:** the equivalent was `@validator('quantity', pre=True)`, which v2 removed.