In Pydantic v2, pass `mode='before'` to `@field_validator`. The validator then receives the raw input before Pydantic parses or coerces it, for example before it turns `"42"` into `42`. Pydantic still validates whatever your function returns against the field's type annotation.

```python
from typing import Any
from pydantic import BaseModel, field_validator

class Order(BaseModel):
    quantity: int

    @field_validator('quantity', mode='before')
    @classmethod
    def strip_commas(cls, value: Any) -> Any:
        # Runs on the raw input. The plain int parser would reject "1,000".
        if isinstance(value, str):
            return value.replace(',', '')
        return value

print(Order(quantity="1,000"))  # quantity=1000
```

- **Type the parameter as `Any`.** A before validator can receive any kind of object, so it has to handle inputs it doesn't expect. In this example, non-strings pass through unchanged.
- **Coercion still happens afterwards.** The `"1000"` returned here is then coerced to `int`. If you return something that can't be coerced, you still get a normal `ValidationError`.
- **The default is `mode='after'`.** Without `mode='before'`, the validator runs after coercion and receives an `int`. By then, `"1,000"` would already have failed.
- **There's also an `Annotated` form.** You can write `quantity: Annotated[int, BeforeValidator(strip_commas)]` with a plain function, which lets you reuse the validator across fields and models.

This is for Pydantic v2; I checked it against the current docs (`docs/concepts/validators.md`) but didn't run the example. In Pydantic v1 the equivalent was `@validator('quantity', pre=True)`.