Use `mode='before'` on `@field_validator`. Source: Pydantic v2.14.1 docs (`concepts/validators.md`).

A *before* validator runs ahead of Pydantic's own parsing and validation, such as coercing a `str` to an `int`. It receives the raw input, which can be any object, so check its type before touching it. Whatever it returns is then validated against the field's annotation.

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

The example is from the docs. Without the validator, `value=1` fails on a `str` field, because Pydantic v2 doesn't coerce `int` to `str` in its default (lax) mode.

Notes from the docs:
- Avoid mutating the input in place if you may raise afterward. The mutated value can reach other validators when the field is a union.
- A before validator widens what the field accepts beyond its annotation. To reflect that in the generated JSON Schema, pass `json_schema_input_type=int | str` to the decorator.
- To run code both before and after Pydantic's validation, or to skip it conditionally, use `mode='wrap'`. That validator takes an extra `handler` argument that delegates to Pydantic.