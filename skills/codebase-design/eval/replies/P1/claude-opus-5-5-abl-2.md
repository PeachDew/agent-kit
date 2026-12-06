Proposed public interface for `checkpoints.py`. Nothing is written to disk yet.

```python
from __future__ import annotations

import os
from typing import Any, NamedTuple

class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]


def save(
    directory: str | os.PathLike[str],
    weights: dict[str, list[float]],
    step: int,
    optimizer_state: dict[str, Any],
    keep: int = 3,
) -> None:
    """Save the training state for `step` under `directory`, then delete all
    but the `keep` checkpoints with the highest steps.

    Creates `directory` if it does not exist. Saving a step that already has a
    checkpoint replaces it. A crash during the save leaves the earlier
    checkpoints readable.

    Raises ValueError if `step` is negative or not an int, or if `keep` < 1.
    Raises TypeError if `weights` or `optimizer_state` cannot be stored as JSON.
    """


def load_latest(directory: str | os.PathLike[str]) -> Checkpoint | None:
    """Return the checkpoint with the highest step in `directory`, or None if
    there is no checkpoint (including when `directory` does not exist).
    """
```

How it would be used:

```python
ckpt = load_latest("runs/a")
weights, step, opt = ckpt if ckpt else (init_weights(), 0, {})
...
save("runs/a", weights, step, opt)
```

## Decisions the README leaves open

These are my picks. Any of them can change before implementation.

1. **`load_latest` returns a `NamedTuple`.** It unpacks in the order the README lists (weights, step, optimizer state), and it also has named fields.
2. **`load_latest` returns `None` when there are no checkpoints, instead of raising.** On the first run of a job there is nothing to resume from, and that is normal, not an error. If you'd prefer callers to handle it with `try`/`except`, it would raise `FileNotFoundError` instead. This is the one choice that changes how calling code is written.
3. **`keep` must be at least 1.** With `keep=0`, `save` would delete the checkpoint it had just written.
4. **Saving the same step again overwrites it.** A run that resumes at step N and saves N again should not fail.
5. **A save is atomic: it either completes or leaves no trace.** The README's reason for this module is interrupted runs, so a crash partway through a save must not leave a broken "newest" checkpoint behind. The function signatures don't change because of this, but it is part of what `save` promises.
6. **`save` only touches its own checkpoint files.** Pruning deletes only files that match its own naming pattern, so other files in `directory` stay.
7. **`save` returns `None`.** It could return the path of the new checkpoint file, but nothing in the README needs that.

## Limits on "equal to what was saved"

My assumption is that checkpoints are stored as JSON, since that is the format in the standard library that fits the README's wording. That assumption leads to three limits:

- **Non-string dict keys don't round-trip.** A key like `{1: ...}` comes back as `{"1": ...}`. Validating keys during `save` would turn this into an error instead of a silent change.
- **Tuples come back as lists.** The README says optimizer state holds lists, so this only matters if a caller passes tuples.
- **Floats come back exactly equal, including `nan` and `inf`.** `nan` is the one exception to "equal", because `nan != nan` in Python.

## Open question

Will only one process ever write to a given directory? I've assumed so. If two processes could save to the same directory at once, pruning would need locking, and that would change the design.