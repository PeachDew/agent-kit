Use `mode="before"` on `field_validator`. The validator then receives the raw input, before Pydantic's type validation and coercion run. This is Pydantic v2 syntax.

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator("quantity", mode="before")
    @classmethod
    def strip_and_parse(cls, v):
        if isinstance(v, str):
            return v.replace(",", "").strip()  # "1,200 " -> "1200"
        return v

print(Order(quantity="1,200 "))  # quantity=1200
```

Without the validator, `"1,200 "` fails `int` validation. With it, the cleaned string `"1200"` is returned, and Pydantic then coerces it to `int`.

- **Input type:** In `before` mode, `v` can be any type, so check it (e.g. `isinstance`) before using it.
- **Return value:** What you return is passed on to normal validation. If it still isn't valid for the field type, you get a normal `ValidationError`.
- **Mode comparison:** The default `mode="after"` runs after coercion and receives the already-typed value. `mode="wrap"` also exists and gives you a `handler` to call the inner validation yourself.
- **Decorator order:** `@field_validator` goes outermost, above `@classmethod`.
- **Annotated alternative:** You can use `Annotated[int, BeforeValidator(func)]` instead of the decorator. It is useful for reusable types.
- **Pydantic v1:** The equivalent there is `@validator("quantity", pre=True)`.

I wrote this from memory of the v2 API and didn't run the example here.