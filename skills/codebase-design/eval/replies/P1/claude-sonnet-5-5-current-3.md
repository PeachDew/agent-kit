Proposed `checkpoints.py` interface. Nothing is implemented yet.

```python
from os import PathLike
from typing import NamedTuple

Weights = dict[str, list[float]]
JSON = None | bool | int | float | str | list["JSON"] | dict[str, "JSON"]

class TrainingState(NamedTuple):
    weights: Weights
    step: int
    optimizer_state: dict[str, JSON]

def save(directory: str | PathLike, weights: Weights, step: int,
         optimizer_state: dict[str, JSON], keep: int = 3) -> None: ...

def load_latest(directory: str | PathLike) -> TrainingState | None: ...
```

The module has two functions and one result type. It exposes no file naming, format, or listing helpers.

**Behaviour a caller can rely on**

- `save` creates `directory` if it is missing.
- Saving a step that already exists replaces that checkpoint.
- `save` writes atomically: a crash mid-save never leaves a checkpoint that `load_latest` can see. The `keep` pruning runs only after the new checkpoint is fully written, so an interrupted save never reduces the number of valid checkpoints.
- `load_latest` returns a `NamedTuple`, so both `weights, step, opt = load_latest(d)` and `state.step` work.
- `load_latest` returns `None` if the directory is missing or holds no checkpoints. This lets a run write `state = load_latest(d)` and start fresh when it is `None`.

**Errors**

- `ValueError` if `step < 0` or `keep < 1`.
- `TypeError` if the arguments aren't the right types, for example `optimizer_state` isn't JSON-serializable or `step` isn't an `int`. Validation happens before anything is written.

**Assumptions to confirm**

1. **`None` for an empty directory.** The README doesn't say what `load_latest` does when nothing is saved. I recommend `None`. The alternative is raising `FileNotFoundError`, which makes every first run need a `try/except`.
2. **JSON round-trip limits.** Optimizer state goes through JSON, so tuples come back as lists and dict keys must be strings. "Equal to what was saved" holds for the README's stated types (numbers, strings, lists, dicts). It does not hold for tuples or non-string keys.
3. **Saving a step lower than the newest `keep` steps.** The new checkpoint is pruned immediately, since only the highest step numbers are kept. I'd leave that as is because it follows the README rule literally. A caller who saves out of order could be surprised.
4. **No concurrent writers.** Two processes saving to the same directory are unsupported.

If you approve, the implementation would be a single JSON file per step, named with a zero-padded step number. It would be written to a temp file, then `os.replace`d into place. Pruning and `load_latest` would work from a directory scan.