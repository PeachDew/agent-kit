Use `mode="before"` on `field_validator` (Pydantic v2). The validator then receives the raw input, before Pydantic coerces it to the field's type.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    tags: list[str]

    @field_validator("tags", mode="before")
    @classmethod
    def split_csv(cls, v):
        # v is the raw input, not yet validated as list[str]
        if isinstance(v, str):
            return [t.strip() for t in v.split(",")]
        return v

print(Item(tags="a, b, c").tags)    # ['a', 'b', 'c']
print(Item(tags=["x", "y"]).tags)   # ['x', 'y']
```

The default mode is `"after"`, where the value has already been coerced and the type is guaranteed. In `"before"` mode, `v` can be anything the caller passed, so type-check it before using it. Whatever you return is then passed to Pydantic's normal validation and coercion, so you can still get a `ValidationError` afterward.

In Pydantic v1 the equivalent is `@validator("tags", pre=True)`.

I wrote this from memory of the v2 API and did not run it here.