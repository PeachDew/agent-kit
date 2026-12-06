Use `mode='before'`. The validator then runs before Pydantic's own parsing and coercion (for example `str` to `int`). Whatever it returns is still validated against the field's annotation afterward.

There are two equivalent forms.

**Decorator form**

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

print(Model(numbers=2))        # numbers=[2]
print(Model(numbers=['1', 2])) # numbers=[1, 2]  (coercion still happens after)
Model(numbers='str')           # ValidationError on numbers.0: not a valid integer
```

**`Annotated` form**

```python
from typing import Annotated, Any
from pydantic import BaseModel, BeforeValidator

def ensure_list(value: Any) -> Any:
    return value if isinstance(value, list) else [value]

class Model(BaseModel):
    numbers: Annotated[list[int], BeforeValidator(ensure_list)]
```

Caveats from the docs (https://pydantic.dev/docs/validation/latest/concepts/validators/, which `docs.pydantic.dev/latest/...` redirects to):

- **Input type:** the validator receives the raw input, which can be any object. Annotate the parameter as `Any` and handle every case. In the example above, a tuple would fail the `isinstance(value, list)` check even though `list[int]` accepts tuples.
- **Ordering with `Annotated`:** before and wrap validators run right to left, and after validators run left to right. Decorator validators are added after the existing metadata.
- **Mutation:** don't mutate the input before raising an error. With unions, the mutated value may reach other validators.
- **JSON schema:** the accepted input type may no longer match the annotation. Pass `json_schema_input_type=int | str` to the decorator or validator to correct it.
- **Defaults:** field defaults aren't validated by default, so your validator won't run on them.
- **Not the same as `mode='plain'`:** a plain validator replaces Pydantic's type validation entirely. A before validator only runs ahead of it.

The page doesn't show a Pydantic version number. It also doesn't say how field-level and model-level `before` validators are ordered relative to each other, so I can't tell you that from the docs.