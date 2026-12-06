Checked against the Pydantic v2.14.1 docs (`docs/concepts/validators.md`), the newest version Context7 lists. To run a validator before type coercion, pass `mode='before'` to `@field_validator`. The docs describe *before* validators as running "before Pydantic's internal parsing and validation (e.g. coercion of a `str` to an `int`)". Whatever your function returns is then validated against the field's type annotation.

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

Points from the docs:

- **Raw input:** the validator receives the raw input, which could be any object, so check its type before using it.
- **Mutation:** don't modify the input in place if your validator might raise a validation error afterwards. With union types, the modified value can reach other validators.
- **JSON Schema:** the schema still reflects only the annotation (`str` here). If the validator also accepts other types, declare them with `json_schema_input_type`, e.g. `@field_validator('value', mode='before', json_schema_input_type=int | str)`.

The same thing can be written with an annotation, `value: Annotated[str, BeforeValidator(fn)]`, using `pydantic.functional_validators.BeforeValidator`. I know this from memory; it wasn't in the documentation excerpt I fetched.

I didn't run the example locally. It's copied from the docs, and the outputs shown are the ones the docs print.