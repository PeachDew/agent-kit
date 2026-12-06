Use a **before validator**. The current Pydantic validators docs (fetched today; `docs.pydantic.dev/latest/...` now redirects to `pydantic.dev/docs/validation/latest/concepts/validators/`) describe two equivalent ways to write one:

1. **Annotated form:** `Annotated[T, BeforeValidator(fn)]`. The docs show this one first and say it's easier to reuse across models.
2. **Decorator form:** `@field_validator('field', mode='before')` placed above `@classmethod`. Use this when one function should apply to several fields.

A before validator receives the raw input before Pydantic coerces it to the field's type (for example, before `"5"` becomes `5`). Pydantic still checks the type after your function returns.

```python
from typing import Annotated, Any
from pydantic import BaseModel, BeforeValidator, field_validator

def strip_commas(v: Any) -> Any:
    return v.replace(',', '') if isinstance(v, str) else v

class Order(BaseModel):
    qty: Annotated[int, BeforeValidator(strip_commas)]   # annotated form
    price: float

    @field_validator('price', mode='before')             # decorator form
    @classmethod
    def strip_dollar(cls, v: Any) -> Any:
        return v.lstrip('$') if isinstance(v, str) else v

print(Order(qty='1,200', price='$9.99'))
# qty=1200 price=9.99
```

I ran this with Pydantic 2.14.4 in a temporary virtual environment, and it printed the output shown. The docs page itself doesn't state a version number.

Caveats from the docs:
- **Any input type can arrive.** Annotate the parameter as `Any`. Pass through anything you don't handle, as the `isinstance` checks above do.
- **Type validation still runs afterward.** If your function returns something that can't be coerced, you get the normal type error.
- **Order when several are stacked:** in `Annotated[...]`, before and wrap validators run right to left, then after validators run left to right. A decorator validator is treated as if it were appended at the end of the annotation.
- **Don't mutate the input and then raise.** With union types, the mutated value can be passed on to other validators.
- **Defaults are skipped.** Default values aren't validated unless you enable that, so your validator won't run on them.
- **JSON Schema can be inaccurate.** If the validator accepts types the annotation doesn't list, pass `json_schema_input_type=...` so the generated schema describes the real accepted input.