In Pydantic v2, pass `mode='before'` to `@field_validator`. The validator then receives the raw input before Pydantic converts it to the annotated type:

```python
from pydantic import BaseModel, field_validator

class User(BaseModel):
    age: int

    @field_validator('age', mode='before')
    @classmethod
    def strip_units(cls, v):
        if isinstance(v, str):
            return v.removesuffix(' years').strip()
        return v

print(User(age='42 years'))  # age=42
```

I ran this with Pydantic 2.14.4 and it printed `age=42`. Without `mode='before'`, the validator would run in the default `'after'` mode. Coercion would fail on `'42 years'` first, so your code would never run.

**Things to know about a `before` validator:**
- `v` can be any type (`str`, `int`, `None`, a dict, and so on), so check the type before you change it. Return anything you don't handle unchanged.
- Whatever you return still goes through normal validation, so it must be something Pydantic can coerce to `int`.

**Reusable alternative:** you can attach the same function through `Annotated` with `BeforeValidator`. This lets you share it across fields and models:

```python
from typing import Annotated
from pydantic import BaseModel, BeforeValidator

Age = Annotated[int, BeforeValidator(lambda v: v.removesuffix(' years') if isinstance(v, str) else v)]

class User(BaseModel):
    age: Age
```

In Pydantic v1, the equivalent was `@validator('age', pre=True)`. That API is deprecated in v2.