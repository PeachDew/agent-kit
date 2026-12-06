Use `mode='before'` on `@field_validator`. This is from the Pydantic v2 docs. I didn't run the code myself.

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

- **Raw input:** the validator receives the raw input, which can be any type, so annotate `value` as `Any`.
- **Coercion after your return:** Pydantic validates whatever you return against the field's type. Here `[2]` is still checked as `list[int]`, and `Model(numbers='str')` fails with an `int_parsing` error on `numbers.0`.
- **Annotated alternative:** `numbers: Annotated[list[int], BeforeValidator(ensure_list)]` does the same thing. It's convenient when you want to reuse the validator across several fields or models.
- **Unions:** avoid mutating the input in place if you might raise later. With unions, the mutated value can be passed to other validators.