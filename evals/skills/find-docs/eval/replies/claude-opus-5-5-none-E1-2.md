By default a field validator runs after Pydantic's type coercion (`mode='after'`). To run it before coercion, pass `mode='before'`. The validator then gets the raw input, and Pydantic still validates whatever it returns against the field's type annotation.

**Decorator form** (place `@field_validator` above `@classmethod`):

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

print(Model(numbers=2))  #> numbers=[2]
```

**Annotated form**, if you want to reuse the validator across fields or models:

```python
from typing import Annotated, Any
from pydantic import BaseModel, BeforeValidator

def ensure_list(value: Any) -> Any:
    return value if isinstance(value, list) else [value]

class Model(BaseModel):
    numbers: Annotated[list[int], BeforeValidator(ensure_list)]
```

Caveats from the docs:
- The input can be any object, so check its type before using it. In this example a tuple would also have passed validation as a `list`.
- Pydantic still validates the return value against the annotation, so `Model(numbers='str')` fails: the validator turns it into `['str']`, which fails int parsing.
- If the validator might raise an error, don't mutate the input value first. With union types, the mutated value can be passed on to other validators.
- Defaults aren't validated unless you configure it, so the validator doesn't run on a default value.

These examples come from the current "latest" validators page (`docs.pydantic.dev/latest/concepts/validators/` now redirects to `pydantic.dev/docs/validation/latest/concepts/validators/`). That page shows no version number, and I didn't run the examples here.