Use `mode='before'` on `@field_validator`. This is from the Pydantic v2.14.1 docs, fetched through Context7. I did not run the example below myself.

```python
from typing import Any

from pydantic import BaseModel, field_validator


class Model(BaseModel):
    value: int

    @field_validator('value', mode='before')
    @classmethod
    def strip_thousands_sep(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.replace(',', '')
        return v


Model(value='1,234')  # value=1234
```

- **Raw input:** a before validator receives the raw input, which can be any object, so check its type (`isinstance`) before using it.
- **What happens to the return value:** Pydantic then validates and coerces whatever the validator returns against the field's annotation.
- **Mutation:** the docs advise against mutating the input in place if you might raise an error afterwards. In unions, the mutated value can be passed on to other validators.
- **Wrap validators:** if you need to run code both before and after Pydantic's validation, use `mode='wrap'`. It takes an extra `handler` argument that calls Pydantic's own validation.
- **JSON schema:** if the raw input type differs from the annotation, `json_schema_input_type=int | str` on the decorator makes the generated JSON Schema reflect the accepted input.