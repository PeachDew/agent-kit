Use `mode='before'` on `@field_validator`. The function then receives the raw input before Pydantic's own parsing, such as coercing a `str` to an `int`. Whatever it returns is validated against the field's type annotation.

```python
from typing import Any

from pydantic import BaseModel, field_validator


class Model(BaseModel):
    value: str

    @field_validator('value', mode='before')
    @classmethod
    def cast_ints(cls, value: Any) -> Any:
        if isinstance(value, int):
            return str(value)
        return value


print(Model(value=1))
#> value='1'
```

In the example, `value: str` would normally reject `1`, because Pydantic v2 doesn't coerce `int` to `str` in its default (lax) mode. The before validator converts it first, so validation passes.

Points from the docs:
- The input is typed `Any`. A before validator has to handle arbitrary objects, so check the type before acting on it.
- Don't mutate the input in place if you may raise an error later in the validator. In a union, the mutated value can be passed on to other validators.
- If the validator accepts more types than the annotation, the generated JSON Schema will be too narrow. Pass `json_schema_input_type=int | str` to the decorator to correct it.
- For code that runs both before and after Pydantic's validation, use `mode='wrap'`. It takes an extra `handler` argument that delegates to Pydantic's validation.

Source: Pydantic v2.14.1 docs (`concepts/validators.md`), fetched through Context7. I didn't run the example myself. It is taken from the docs, including the `#>` output.