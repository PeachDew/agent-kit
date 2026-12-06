Proposed interface. The README already fixes the two function names, their parameters and the `keep=3` default. Everything else below is my proposal.

```python
# checkpoints.py — public interface (stubs only)
from __future__ import annotations

import os
from typing import Any, NamedTuple

Weights = dict[str, list[float]]
OptimizerState = dict[str, Any]   # JSON-compatible values only


class Checkpoint(NamedTuple):
    weights: Weights
    step: int
    optimizer_state: OptimizerState


def save(
    directory: str | os.PathLike[str],
    weights: Weights,
    step: int,
    optimizer_state: OptimizerState,
    keep: int = 3,
) -> None:
    """Write the state for `step` under `directory`, then delete all but the
    `keep` checkpoints with the highest steps.

    Creates `directory` if it is missing. If a checkpoint for `step` already
    exists, it is replaced. The write is atomic: an interruption leaves either
    the old set of checkpoints or the new one, never a partial file.

    Raises:
        ValueError: `step` is negative or `keep` < 1.
        TypeError:  `step` is not an int (bool is rejected), or the state
                    is not JSON-serialisable.
    """


def load_latest(directory: str | os.PathLike[str]) -> Checkpoint:
    """Return the checkpoint with the highest step under `directory`.

    Raises:
        FileNotFoundError: `directory` does not exist or holds no checkpoints.
    """
```

## Decisions and reasons

- **`load_latest` returns a `NamedTuple`.** Its field order matches the README ("the weights, the step and the optimizer state"), so `weights, step, opt = load_latest(d)` works, and so does `ckpt.step`.
- **No checkpoint raises `FileNotFoundError` instead of returning `None`.** Returning `None` makes the return type optional. A caller that unpacks the result then gets an unclear `TypeError: cannot unpack non-iterable NoneType`. A fresh run catches the exception explicitly:
  ```python
  try:
      weights, start, opt = load_latest(d)
  except FileNotFoundError:
      weights, start, opt = init(), 0, {}
  ```
- **`keep < 1` is rejected.** With `keep=0`, the checkpoint that was just written would be deleted.
- **Atomic writes.** The README does not require them. I added the guarantee because the README's stated reason for the module is that runs get interrupted, and a half-written newest file would make `load_latest` fail on exactly the restart it exists for. Implementation plan: write to a temp file in the same directory, then `os.replace`.
- **The on-disk format stays private.** Callers should rely only on `save` and `load_latest`. Pruning will delete only files that match the module's own naming pattern, so other files in `directory` are left alone.

## Assumptions that would change the design if wrong

1. **One writer per directory.** Two processes calling `save` on the same directory could race during pruning. Supporting that would require file locking.
2. **Saving a step lower than existing ones.** The README's rule ("keep the highest step numbers") means that saving step 5 when steps 10, 20 and 30 exist, with `keep=3`, deletes step 5 straight away. I'm following the README literally here. If rollback-and-retrain is a use case, the rule should be "keep the most recent saves" instead.
3. **"Equal to what was saved" has JSON limits.** This is inference from how the `json` module behaves, not something I tested. Tuples come back as lists, and non-string dict keys come back as strings. `NaN` round-trips through Python's `json` but never compares equal to itself. I'd document these limits rather than reject such inputs. The alternative is to validate inputs strictly on `save`.

Nothing is implemented or run yet. `checkpoints.py` doesn't exist in the repo.