Use `mode='before'` on `@field_validator`, or wrap the field type in `Annotated[..., BeforeValidator(func)]`. This follows the current Pydantic validators page, which now redirects to `pydantic.dev/docs/validation/latest/concepts/validators/`. The page doesn't show a version number. A subagent fetched and read it for me. I didn't run the code below myself.

The docs say before validators "run before Pydantic's internal parsing and validation (e.g. coercion of a `str` to an `int`)". The function receives the raw input, which can be anything, so type its argument as `Any`. Whatever it returns is then validated against the field's annotation as usual.

```python
from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator, field_validator


def ensure_list(value: Any) -> Any:
    return value if isinstance(value, list) else [value]


# Annotated form
class A(BaseModel):
    numbers: Annotated[list[int], BeforeValidator(ensure_list)]


# Decorator form
class B(BaseModel):
    numbers: list[int]

    @field_validator('numbers', mode='before')
    @classmethod
    def _ensure_list(cls, value: Any) -> Any:
        return ensure_list(value)


A(numbers=2)      # numbers=[2]
A(numbers='str')  # ValidationError: int_parsing (the list is built first, then 'str' fails as int)
```

Notes from the docs:
- **Modes:** `after` is the default and runs after Pydantic's validation. `before` runs first and then Pydantic validates the result. `plain` ends validation immediately, with no type validation afterward. `wrap` receives a handler, so it can run code before and after the handler, or skip it.
- **Ordering:** with `Annotated`, `before` and `wrap` validators run right to left, then `after` validators run left to right.
- **Caution:** don't mutate the input if you raise an error later. The mutated value may be passed to other validators when the field is a union.