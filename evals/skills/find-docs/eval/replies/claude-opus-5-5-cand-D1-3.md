In Pydantic v2, pass `mode='before'` to `@field_validator`. The validator then gets the raw input before Pydantic checks or converts its type:

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    tags: list[str]

    @field_validator('tags', mode='before')
    @classmethod
    def split_csv(cls, v):
        if isinstance(v, str):  # v is the raw input and can be any type
            return [t.strip() for t in v.split(',')]
        return v  # anything else goes on to normal list[str] validation

Item(tags='a, b,c')   # tags=['a', 'b', 'c']
Item(tags=['x'])      # tags=['x']
```

I ran this with Pydantic 2.14.4 and got the output shown in the comments.

Things to know:

- **The default mode is `'after'`.** An after validator runs once the value has already been coerced to `list[str]`. If you passed `'a, b,c'` without the before validator, it would fail validation because a string isn't a list.
- **Return a value the type can accept.** Whatever your before validator returns still goes through type validation, so it only has to be convertible to the field's type.
- **You can also attach it with `Annotated`:**
  ```python
  from typing import Annotated
  from pydantic import BeforeValidator

  CsvList = Annotated[list[str], BeforeValidator(lambda v: v.split(',') if isinstance(v, str) else v)]

  class Item(BaseModel):
      tags: CsvList
  ```
  This lets you reuse the same validator on several fields.
- **In Pydantic v1** the equivalent was `@validator('tags', pre=True)`. That still works in v2 but is deprecated.