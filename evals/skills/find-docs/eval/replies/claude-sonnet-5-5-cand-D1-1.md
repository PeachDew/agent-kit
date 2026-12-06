Pass `mode='before'` to `@field_validator`. The validator then receives the raw input, before Pydantic coerces it. Whatever it returns is still validated against the field's type.

```python
from typing import Any

from pydantic import BaseModel, ValidationError, field_validator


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

try:
    Model(numbers='str')
except ValidationError as err:
    print(err)
    # numbers.0
    #   Input should be a valid integer, unable to parse string as an integer
```

- **Raw input:** annotate `value` as `Any`, because a before validator can receive any object. You have to handle every input shape yourself. For example, a tuple would normally validate as a `list`, but this validator would wrap it in a list.
- **Still validated:** `Model(numbers='str')` becomes `['str']` and then fails `int` validation. The before validator doesn't skip coercion. It only changes what coercion receives.
- **Mutation:** avoid mutating the input in place if you might raise afterwards. In unions, the mutated value can be passed on to other validators.

You can also write it with `Annotated`, which lets you reuse the validator across fields:

```python
from typing import Annotated
from pydantic import BeforeValidator

numbers: Annotated[list[int], BeforeValidator(ensure_list)]
```

This is from the Pydantic docs on `/pydantic/pydantic` via Context7. It describes Pydantic v2, and I didn't pin a specific minor version. I didn't run the example myself. The output shown comes from the docs.