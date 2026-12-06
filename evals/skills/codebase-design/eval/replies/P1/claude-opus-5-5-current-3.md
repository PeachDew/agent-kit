The README fixes the two function names and their parameters. Everything else below is my proposal. Where the README is silent and the answer changes what callers see, I've marked the choice as a decision for you.

```python
"""Save training state periodically and resume from the newest save."""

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
    """Save the state for `step` under `directory`, then delete older checkpoints
    so that only the `keep` highest steps remain.

    Creates `directory` if it does not exist. Saving a step that already exists
    replaces that checkpoint. Only files this module wrote are deleted; other
    files in `directory` are left alone.

    If the process is interrupted during a save, the previous checkpoints stay
    intact and `load_latest` never returns a partly written one.

    Raises ValueError if `step` < 0 or `keep` < 1.
    Raises TypeError if `optimizer_state` is not JSON-serializable.
    """


def load_latest(directory: str | os.PathLike[str]) -> Checkpoint | None:
    """Return the checkpoint with the highest step in `directory`, or None if
    the directory does not exist or holds no checkpoints.
    """
```

Usage on restart:

```python
ckpt = load_latest("runs/exp1")
if ckpt is None:
    weights, step, opt = init_weights(), 0, {}
else:
    weights, step, opt = ckpt          # also ckpt.weights, ckpt.step, ...
```

## Decisions for you

1. **What `load_latest` does when there are no checkpoints.** I recommend returning `None`. On a run's first start, finding no checkpoint is the normal case, so it shouldn't need a `try`. The alternative is raising `FileNotFoundError`, which is stricter but makes every caller wrap the call.
2. **What `load_latest` returns.** I chose a `NamedTuple`. The README lists the result as "weights, step, optimizer state", and a NamedTuple unpacks in that order like a plain tuple while also giving named fields. A plain tuple would do the same job without the names.
3. **What happens when you save a step that already exists.** I chose to overwrite it, which suits a run that restarts and saves the same step again. Raising an error is the alternative.

## Assumptions

- **Crash safety is part of the contract.** The README's motivation is interrupted runs, so I've written into the interface that a crash during `save` must never leave a partial checkpoint that `load_latest` would return. The planned way to do this is to write a temp file and then call `os.replace`. If you think this is over-scoping, it is the one item to cut.
- **Saved values come back exactly equal.** I plan to store everything as JSON. Python's `json` writes floats using shortest round-trip `repr`, so they read back identical. It also writes NaN and infinity by default, though that output isn't strict JSON. One side effect: tuples in `optimizer_state` come back as lists, so for those values "equal to what was saved" holds only for JSON-native types. I haven't run anything to check this.
- **"Newest" means highest step**, as the README says, not the most recent modification time.

Nothing has been written to the repo yet. When you approve the interface, I'll put the stub into `checkpoints.py`.