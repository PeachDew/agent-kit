Pass `mode='before'` to `@field_validator`. This is from the Pydantic v2.14.1 docs (Context7), and I didn't run the example myself.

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

How it works:
- A `before` validator receives the raw input, before Pydantic's own parsing and coercion (for example `str` to `int`). The input can be any object, so type-check it inside the validator, as the `isinstance` check does above.
- Whatever the validator returns is then validated against the field's annotation. Here `str` would normally reject `1` in strict mode, but the validator converts it first.
- Don't mutate the input in place if you may raise an error later in the validator. With unions, the mutated value can be passed on to other validators.

`mode='after'` is the default and runs after coercion, so it receives the already-typed value. `mode='wrap'` takes an extra `handler` argument. It lets you run code both before and after Pydantic's validation, or skip the handler and stop validation early.

Because a `before` validator widens what the field accepts, the generated JSON Schema will no longer match the real input. To fix that, pass `json_schema_input_type=int | str` to `field_validator`.