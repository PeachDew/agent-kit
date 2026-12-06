Use `mode='before'` on `@field_validator`, or wrap the validator in `BeforeValidator` inside `Annotated`. Both run before Pydantic's own validation and coercion for that field. This is from the current docs at `pydantic.dev/docs/validation/latest/concepts/validators/`. I haven't run the example below.

```python
from typing import Annotated, Any
from pydantic import BaseModel, BeforeValidator, field_validator

# Decorator form
class Model(BaseModel):
    numbers: list[int]

    @field_validator('numbers', mode='before')
    @classmethod
    def ensure_list(cls, value: Any) -> Any:
        return value if isinstance(value, (list, tuple, set)) else [value]

# Annotated form (reusable across models)
def ensure_list(value: Any) -> Any:
    return value if isinstance(value, (list, tuple, set)) else [value]

class Model2(BaseModel):
    numbers: Annotated[list[int], BeforeValidator(ensure_list)]

Model(numbers=2)      # numbers=[2]
Model(numbers='str')  # fails with int_parsing: Pydantic still validates the returned value
```

Caveats the docs state:
- The validator receives the raw input, so annotate `value` as `Any` and handle every shape it might take (for example tuples).
- Pydantic validates whatever you return against the field's annotation afterward, so a before validator doesn't skip validation.
- Don't mutate the input if you might raise later. In unions, other members can receive the mutated value.
- With several validators, before and wrap validators run right to left, then after validators run left to right.
- Defaults aren't validated unless configured, so the validator doesn't run on them.
- If the accepted input differs from the annotation, set `json_schema_input_type` on `field_validator` so the JSON schema reflects it.
- A before validator can raise `PydanticUseDefault()` to fall back to the field default.

The docs' examples always put `@classmethod` under `@field_validator`. The page doesn't say whether it's required, so I'd keep it.

The old `/latest/concepts/validators/` URL redirects to the new address above. The page shows no version number, so I can't tell you which Pydantic 2.x release it corresponds to.