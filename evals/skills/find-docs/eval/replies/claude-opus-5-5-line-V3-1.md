In Pydantic v2, pass `mode='before'` to `@field_validator`. A before validator gets the raw input before Pydantic parses or coerces it, so it can turn that input into something the declared type will accept.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    tags: list[str]
    price: float

    @field_validator('tags', mode='before')
    @classmethod
    def split_csv(cls, v):
        if isinstance(v, str):          # "a, b,c" -> ["a", "b", "c"]
            return [s.strip() for s in v.split(',')]
        return v                        # pass anything else through unchanged

    @field_validator('price', mode='before')
    @classmethod
    def strip_currency(cls, v):
        if isinstance(v, str):          # "$1,299.50" -> "1299.50"
            return v.lstrip('$').replace(',', '')
        return v

print(Item(tags='a, b,c', price='$1,299.50'))
# tags=['a', 'b', 'c'] price=1299.5
```

I ran this with Pydantic 2.14.4 and got the output shown.

- **Raw input:** `v` can be any type, because the input hasn't been checked yet. Use `isinstance` checks and return any value you don't handle unchanged, so Pydantic's normal validation still runs on it.
- **Where it runs:** whatever the before validator returns then goes through the normal type validation. Without the validators above, `'a, b,c'` fails as `list[str]` and `'$1,299.50'` fails as `float`.
- **Other modes:** `'after'` is the default and runs on the already-coerced value. `'wrap'` gets a `handler` argument so you can run code both before and after Pydantic's own validation. `'plain'` replaces Pydantic's validation completely.
- **Reusable form:** to use the same logic on several fields or models, attach it to the type instead: `Annotated[float, BeforeValidator(strip_currency)]`.
- **Pydantic v1:** the equivalent is `@validator('price', pre=True)`. It is deprecated in v2.