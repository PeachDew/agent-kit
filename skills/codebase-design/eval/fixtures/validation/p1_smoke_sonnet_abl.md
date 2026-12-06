`checkpoints.py` doesn't exist yet, so this is a proposal from the README alone. I haven't written any code.

```python
# checkpoints.py  (standard library only)
from pathlib import Path
from typing import Any, NamedTuple, Union

PathLike = Union[str, Path]

class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]   # JSON-compatible values only

def save(directory: PathLike, weights: dict[str, list[float]], step: int,
         optimizer_state: dict[str, Any], keep: int = 3) -> None:
    """Save the state for `step` under `directory`, then prune so that only
    the `keep` highest-step checkpoints remain."""

def load_latest(directory: PathLike) -> Checkpoint:
    """Return the checkpoint with the highest step."""
```

**Decisions**

1. `load_latest` returns a `Checkpoint` named tuple. It unpacks in the README's order, `weights, step, optimizer_state = load_latest(d)`, and its fields are also accessible by name.
2. `save` creates `directory` if it is missing.
3. `save` returns `None`.
4. A `step` that already exists is overwritten. This is the likely case when a run restarts from an older checkpoint.
5. `save` raises `ValueError` for a negative or non-int `step`, or for `keep < 1`. With `keep=0` the save would delete the checkpoint it just wrote.
6. `load_latest` raises `FileNotFoundError` when `directory` is missing or holds no checkpoints. A fresh run then catches it to start from scratch. The alternative is returning `None`, which is easier to ignore by mistake.
7. Validation of weights and optimizer state is left to `json` serialization, which raises `TypeError` on non-JSON values.

**Implementation notes** (internal, not part of the interface)

- Each checkpoint would be one file, e.g. `ckpt-<step zero-padded>.json`.
- The write would go to a temp file and then `os.replace`, so an interruption mid-save can't leave a corrupt "latest" checkpoint. This matters because the README says runs get interrupted.
- Pruning would run after the new file is in place, and would ignore files that don't match the naming pattern.

**Assumptions that would change the design if wrong**

- JSON storage is fine. Floats round-trip exactly in Python's `json`, but `nan` and `inf` only work through non-standard JSON extensions.
- Steps are unique per directory. There is one run per directory.
- Calls aren't concurrent. There is no locking.

Decisions 4 and 6 are the ones I'd most like you to confirm.