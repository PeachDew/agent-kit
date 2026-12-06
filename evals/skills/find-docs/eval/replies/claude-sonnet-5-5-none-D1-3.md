Use `mode="before"`. In Pydantic v2, a `before` validator receives the raw input, before the field's type validation (coercion) runs.

```python
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    tags: list[str]

    @field_validator("tags", mode="before")
    @classmethod
    def split_csv(cls, v):
        # v is the raw input, not yet a list[str]
        if isinstance(v, str):
            return [t.strip() for t in v.split(",")]
        return v

print(Order(tags="a, b, c").tags)    # ['a', 'b', 'c']
print(Order(tags=["x", "y"]).tags)   # ['x', 'y']
```

Without the `before` validator, `tags="a, b, c"` would fail, because a `str` isn't a valid `list[str]`. The validator reshapes the input first, and Pydantic then validates and coerces the returned value as normal.

Related points:

- **Modes:** `after` (the default) runs after coercion and sees the typed value. `before` sees raw input of any type, so check types defensively. `wrap` gets the raw value plus a `handler` callable, so you can run code before and after the inner validation. `plain` replaces the built-in validation entirely.
- **Annotated form:** `tags: Annotated[list[str], BeforeValidator(split_csv)]` does the same without a decorator. It's useful for reusable types.
- **v1:** The equivalent is `@validator("tags", pre=True)`. I haven't run the example above in this session, and it assumes Pydantic v2.