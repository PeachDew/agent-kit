In Pydantic v2, pass `mode="before"` to `@field_validator`. The validator then gets the raw input before Pydantic converts it to the annotated type:

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_commas(cls, v):
        if isinstance(v, str):
            return v.replace(",", "")  # "1,250" -> "1250", then coerced to int
        return v

print(Order(quantity="1,250"))  # quantity=1250
```

I ran this with Pydantic 2.14.4 and it printed `quantity=1250`. Without `mode="before"`, the validator would run in the default `"after"` mode. In that mode, `"1,250"` fails `int` parsing before your code runs, so you get a `ValidationError`.

Things to know:
- **The input can be anything.** A before-validator gets the input exactly as passed in, which could be a string, a number, or `None`. Check the type before you change it, as the `isinstance` check does above, and return other values unchanged.
- **Other modes:** `"after"` (the default) runs on the value once it has the correct type. `"wrap"` gets the raw value and a `handler`, so you can run code both before and after Pydantic's own validation. `"plain"` replaces Pydantic's validation completely.
- **Pydantic v1:** the equivalent is `@validator("quantity", pre=True)`.