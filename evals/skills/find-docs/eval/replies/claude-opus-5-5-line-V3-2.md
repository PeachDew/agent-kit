In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then gets the raw input before Pydantic parses it into the annotated type:

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_commas(cls, v):
        # v is the raw input, which may be a str, int, None, etc.
        if isinstance(v, str):
            return v.replace(",", "")
        return v

print(Order(quantity="1,200"))  # quantity=1200
```

Without `mode="before"`, the default is `mode="after"`. In that mode `"1,200"` fails `int` parsing before your validator ever runs.

Some details:
- **What a before validator receives:** raw input of any type. Handle the types you expect and return everything else unchanged, so normal validation still runs on it.
- **Annotated form:** you can attach the same logic to the type instead of the model, which makes it reusable:
  `quantity: Annotated[int, BeforeValidator(lambda v: v.replace(",", "") if isinstance(v, str) else v)]`
- **Pydantic v1:** the equivalent is `@validator("quantity", pre=True)`. It is deprecated in v2.

I couldn't run the example because Pydantic isn't installed here. The code follows the documented v2 API.