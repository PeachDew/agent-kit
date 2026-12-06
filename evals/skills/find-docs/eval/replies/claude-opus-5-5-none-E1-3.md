Pass `mode='before'` to `@field_validator`. The default is `'after'`, which runs once Pydantic has already coerced the value to the annotated type. A before validator gets the raw input first. Whatever it returns is then validated against the annotation as usual.

I checked this against the current docs at https://pydantic.dev/docs/validation/latest/concepts/validators/ (the old `docs.pydantic.dev` URL now redirects there). The page doesn't state a version number. I ran the example below with Pydantic 2.14.4, and the outputs in the comments are what it printed.

```python
from typing import Any
from pydantic import BaseModel, field_validator

class Model(BaseModel):
    numbers: list[int]

    @field_validator('numbers', mode='before')
    @classmethod
    def ensure_list(cls, value: Any) -> Any:
        # Raw input: could be anything, so type it as Any
        if not isinstance(value, (list, tuple)):
            return [value]
        return value

Model(numbers='2')   # numbers=[2]   ('2' wrapped, then coerced to int)
Model(numbers='x')   # ValidationError: int_parsing at ('numbers', 0)
```

You can get the same behaviour with the `Annotated` form:

```python
from typing import Annotated
from pydantic import BeforeValidator

numbers: Annotated[list[int], BeforeValidator(ensure_list)]  # ensure_list(value) as a plain function
```

Caveats from the docs:

- **The input can be any object.** Type the parameter as `Any` and handle every case. For example, a tuple is valid for `list[int]`, so a check for `list` alone would wrap the tuple in another list by mistake. That's why the example checks `(list, tuple)`.
- **Type validation still runs afterwards.** If you want to skip it entirely, use `mode='plain'` / `PlainValidator`.
- **Don't mutate the input and then raise an error.** With unions, the mutated value may be passed on to other validators.
- **Order with `Annotated`:** before validators run right to left. Validators added with the decorator run last.
- **Defaults aren't validated** unless you turn on `validate_default`.
- **JSON schema:** if the accepted input differs from the annotation, set `json_schema_input_type`.