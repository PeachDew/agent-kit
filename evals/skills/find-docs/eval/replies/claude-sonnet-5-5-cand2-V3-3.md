Use `mode="before"` on `@field_validator`. The validator then receives the raw input, before Pydantic validates or coerces it to the field's type.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    tags: list[str]
    qty: int

    @field_validator("tags", mode="before")
    @classmethod
    def split_csv(cls, v):
        # runs on the raw input, before list[str] validation
        if isinstance(v, str):
            return [t.strip() for t in v.split(",")]
        return v

print(Item(tags="a, b, c", qty="3"))
# tags=['a', 'b', 'c'] qty=3
```

Without the `before` validator, `tags="a, b, c"` would fail, because a `str` is not a valid `list[str]`. `qty="3"` is still coerced to `3` by the normal int validation.

Notes:
- The default is `mode="after"`, which runs after coercion and sees the already-typed value.
- A `before` validator must return the value to pass on. Whatever it returns is then coerced and validated against the field type.
- `mode="wrap"` is also available if you need to run code both before and after the standard validation, via a `handler` argument.
- Stack `@classmethod` under `@field_validator`, as shown. This is the Pydantic v2 API. In v1 the equivalent was `@validator(..., pre=True)`.

I wrote this from memory of the v2 API and did not run it here.