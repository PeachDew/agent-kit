In Pydantic v2, pass `mode="before"` to `@field_validator`. A before validator receives the raw input before Pydantic validates and coerces it to the annotated type. It has to return something Pydantic can then validate.

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    tags: list[int]

    @field_validator("tags", mode="before")
    @classmethod
    def split_csv(cls, v):
        # v is the raw input: could be "1,2,3", a list, anything
        if isinstance(v, str):
            return v.split(",")
        return v

print(Item(tags="1,2,3"))   # tags=[1, 2, 3]
print(Item(tags=[4, "5"]))  # tags=[4, 5]
```

I ran this with Pydantic 2.14.4 and got the output shown in the comments. Your validator turns `"1,2,3"` into `["1", "2", "3"]`, and Pydantic's own coercion then turns those strings into `int`s.

Other options:
- **Other modes:** `mode="after"` (the default) runs after coercion, so the value already has the declared type. `mode="wrap"` takes a `handler` argument, so you can run code both before and after Pydantic's validation.
- **Annotated form:** `tags: Annotated[list[int], BeforeValidator(split_csv)]` (with `BeforeValidator` from `pydantic`) does the same thing, and you can reuse it across fields.
- **Pydantic v1:** the equivalent is `@validator("tags", pre=True)`. It's deprecated in v2.