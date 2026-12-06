## Proposed interface

```python
class Checkpoint(NamedTuple):
    weights: dict
    step: int
    optimizer_state: dict

def save(directory, weights, step, optimizer_state, keep=3): ...
def load_latest(directory): ...
```

## Alternatives considered

- A `CheckpointManager` class holding the directory and `keep`: more setup for every caller.
- A context manager that saves on exit: hides when a save happens.
- Returning `None` instead of raising when nothing is saved.
