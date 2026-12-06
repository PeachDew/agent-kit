In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then receives the raw input before Pydantic parses or coerces it to the field's type:

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_commas(cls, v):
        if isinstance(v, str):
            return v.replace(",", "")
        return v

print(Order(quantity="1,000"))  # quantity=1000
```

I ran this with Pydantic 2.14.4 and it printed `quantity=1000`. Without `mode="before"`, the validator runs after `int` validation, and `"1,000"` fails before your code ever sees it.

- **Raw input:** a before validator can receive any type (a string, `None`, a dict, and so on), so check the type before you change the value.
- **Return value:** whatever you return still goes through normal type validation.
- **Pydantic v1:** the older equivalent is `@validator("quantity", pre=True)`. It's deprecated in v2.
- **Reusable types:** to attach the same logic to a type instead of one model, use `Annotated[int, BeforeValidator(func)]` (import `BeforeValidator` from `pydantic`).