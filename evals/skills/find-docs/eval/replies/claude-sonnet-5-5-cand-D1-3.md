Pass `mode='before'` to `@field_validator`. The validator then receives the raw input, before Pydantic's own parsing and coercion, and its return value is validated against the field's type. This is from the Pydantic v2 docs.

```python
from typing import Any
from pydantic import BaseModel, field_validator


class Model(BaseModel):
    numbers: list[int]

    @field_validator('numbers', mode='before')
    @classmethod
    def ensure_list(cls, value: Any) -> Any:
        if not isinstance(value, list):
            return [value]
        return value


print(Model(numbers=2))
#> numbers=[2]
```

`Model(numbers=2)` would normally fail because `2` is not a list. The before validator wraps it first, and Pydantic then validates `[2]` as `list[int]`.

You can also attach the validator to the type with `Annotated`. This lets you reuse it across fields and models:

```python
from typing import Annotated, Any
from pydantic import BaseModel, BeforeValidator


def ensure_list(value: Any) -> Any:
    return value if isinstance(value, list) else [value]


class Model(BaseModel):
    numbers: Annotated[list[int], BeforeValidator(ensure_list)]
```

- **Type your input as `Any`.** The raw input can be any object, so you have to handle every case yourself. For example, a tuple would normally validate as a `list`, but this validator wraps it in a list.
- **Coercion still runs afterwards.** If the before validator returns something invalid, such as `'str'` for `list[int]`, Pydantic still raises a `ValidationError`.
- **Avoid mutating the input in place if you might raise later.** With unions, the mutated value can be passed on to other validators.