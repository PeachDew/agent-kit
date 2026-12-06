Below is a proposed interface. It follows the README's signatures exactly and adds a few behaviours the README leaves open, each marked as a decision for you to confirm. Nothing is written to disk yet.

```python
# checkpoints.py
from __future__ import annotations

import os
from typing import Any, NamedTuple

JSONValue = Any  # number, str, bool, None, list, or dict with str keys


class Checkpoint(NamedTuple):
    """A restored training state. Unpacks as (weights, step, optimizer_state)."""
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, JSONValue]


def save(
    directory: str | os.PathLike[str],
    weights: dict[str, list[float]],
    step: int,
    optimizer_state: dict[str, JSONValue],
    keep: int = 3,
) -> None:
    """Save the state for `step` under `directory`, then prune old checkpoints.

    - Creates `directory` if it does not exist.
    - Atomic: if the process dies mid-save, `load_latest` still sees the
      previous checkpoint, never a partial one.
    - A second save of the same `step` replaces the first.
    - Afterwards only the `keep` checkpoints with the highest steps remain.
      Files in `directory` that this module did not write are left untouched.

    Raises:
        ValueError: `step` is negative, or `keep` < 1.
        TypeError: `step` is not an int (bool rejected), or the state
            contains values that cannot be stored as JSON.
    """


def load_latest(directory: str | os.PathLike[str]) -> Checkpoint | None:
    """Return the checkpoint with the highest step under `directory`.

    Returns None if `directory` does not exist or holds no checkpoints,
    so a run can write:

        ckpt = load_latest(d)
        start = 0 if ckpt is None else ckpt.step + 1
    """
```

## Decisions the README leaves open

1. **Return type is a `NamedTuple`.** `w, s, o = load_latest(d)` works, and so does `ckpt.step`. A plain tuple would also meet the README; the named fields make call sites easier to read and cost nothing.
2. **No checkpoint gives `None`, not an exception.** Starting fresh is the normal first-run path, so I don't treat it as an error. If you'd rather it raise `FileNotFoundError`, the only change is the return annotation.
3. **`keep` must be ≥ 1.** With `keep=0` the save would delete the checkpoint it had just written, which defeats the point of saving.
4. **Saves are atomic.** The README doesn't ask for this explicitly. I include it because the module exists to survive interruptions, and a crash during `save` is one of them. It belongs in the contract because callers rely on it.
5. **Pruning only touches the module's own files.** That makes it safe to point the module at a directory that also holds logs or configs.

## Consequences of the spec worth knowing

- **Saving a lower step than the existing ones deletes it immediately.** Suppose steps 10, 20 and 30 exist and you save step 5 with `keep=3`. The README says the highest steps remain, so step 5 is pruned at once. This would bite if you rolled back to an earlier step and kept training from there. I'd follow the README as written. The alternative is to rank checkpoints by save time, which contradicts the README, so I'd want your decision before doing that.
- **"Equal to what was saved" depends on JSON-compatible input.** Python's `json` round-trips floats exactly, including `NaN` and `inf`, and keeps ints as ints. But tuples come back as lists, and non-string dict keys come back as strings. My plan is to raise `TypeError` on non-string keys and to accept tuples, which come back as lists.
- **I'm assuming one writer per directory.** Two processes saving into the same directory at once are not covered.