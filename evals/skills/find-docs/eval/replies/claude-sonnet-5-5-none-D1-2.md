Use `mode="before"`. A `before` validator receives the raw input, so you can normalize it before Pydantic's own validation and coercion run.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    price: int

    @field_validator("price", mode="before")
    @classmethod
    def strip_currency(cls, v):
        if isinstance(v, str):
            return v.replace("$", "").replace(",", "")
        return v

print(Item(price="$1,200"))  # price=1200
```

Without the validator, `"$1,200"` fails `int` parsing. With it, the string is cleaned first. Pydantic then coerces `"1200"` to `1200`.

The modes differ in when they run:

- `before`: runs before coercion. `v` is the raw input and can be any type, so check it with `isinstance`.
- `after` (the default): runs after coercion. `v` is already an `int`.
- `wrap`: receives the raw value and a `handler`. You decide when to call the handler, which runs the standard validation. This lets you run code both before and after, or catch errors.

You can also use the `Annotated` form: `price: Annotated[int, BeforeValidator(fn)]`.

I haven't run this example in this session. It follows the Pydantic v2 API. In v1 the equivalent is `@validator("price", pre=True)`.