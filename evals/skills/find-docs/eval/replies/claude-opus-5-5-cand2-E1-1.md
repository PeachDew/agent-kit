Pass `mode='before'` to `@field_validator`. This is from the Pydantic v2.14.1 docs (`docs/concepts/validators.md`), the newest version Context7 lists.

A before validator receives the raw input before Pydantic parses or coerces it, for example before a `str` is turned into an `int`. Whatever it returns is then validated against the field's type annotation. The input could be any object, so check its type before you use it.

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


print(Model(value='a'))  # value='a'
print(Model(value=1))    # value='1'
```

This example is copied from the docs. I did not run it here.

Notes from the same page:
- **Default is after:** without `mode='before'`, a `field_validator` runs after Pydantic's own validation, so it only ever sees the coerced value.
- **JSON Schema:** the schema still shows only the annotated type (`str` here). To make it list the extra inputs you accept, add `json_schema_input_type=int | str` to the decorator.
- **Unions:** don't change the input object in place if your validator might raise an error afterward. With union types, the changed value can be passed on to other validators.

The docs also describe an annotated form, `value: Annotated[str, BeforeValidator(func)]`, which works the same way. The fetched excerpt confirms only the decorator form, so I'm citing the annotated form from memory.