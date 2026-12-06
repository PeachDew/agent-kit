In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then receives the raw input value before Pydantic's type validation and coercion run, and whatever it returns goes on to that validation step.

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int
    tags: list[str]

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_commas(cls, v):
        # v is the raw input, e.g. the string "1,000", not yet an int
        if isinstance(v, str):
            return v.replace(",", "")
        return v

    @field_validator("tags", mode="before")
    @classmethod
    def split_csv(cls, v):
        # Accept "a,b,c" as well as ["a", "b", "c"]
        if isinstance(v, str):
            return [t.strip() for t in v.split(",")]
        return v

print(Order(quantity="1,000", tags="red, blue"))
# quantity=1000 tags=['red', 'blue']
```

Without `mode="before"`, `"1,000"` fails `int` validation before your validator ever runs.

- **Input type:** the value can be anything the caller passed, so check its type and return other values unchanged.
- **Other modes:** the default is `mode="after"`, which receives the already-validated value. `mode="wrap"` gives you a `handler` so you can run code both before and after the standard validation.
- **Pydantic v1:** the equivalent is `@validator("quantity", pre=True)`.

I wrote this from knowledge of the Pydantic v2 API and didn't run it here.