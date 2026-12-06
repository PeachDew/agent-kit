## Proposed public interface for `checkpoints.py`

This is a proposal only. Nothing is written yet.

```python
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Checkpoint:
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict          # JSON-compatible values

class NoCheckpointError(Exception):
    """load_latest found no checkpoint in the directory."""

def save(directory: str | Path, weights: dict[str, list[float]], step: int,
         optimizer_state: dict, keep: int = 3) -> None: ...

def load_latest(directory: str | Path) -> Checkpoint: ...
```

`__all__ = ["save", "load_latest", "Checkpoint", "NoCheckpointError"]`. Everything else is private.

### Decisions to confirm

The README doesn't settle these. Each choice below is my default.

1. **Return type of `load_latest`.** It returns a `Checkpoint` dataclass, not a bare 3-tuple. The README says it returns "the weights, the step and the optimizer state". A tuple `(weights, step, optimizer_state)` would match that wording literally, and the dataclass can still be unpacked if it is made iterable. I chose the dataclass because the three values are easy to misorder. If you prefer the plain tuple, that's a one-line change.
2. **Empty or missing directory.** `load_latest` raises `NoCheckpointError`. A fresh run would catch it to start from scratch. Returning `None` is the alternative, but it would force a `None` check at every call site.
3. **Saving a step that already exists.** `save` overwrites it. This keeps a restarted run idempotent.
4. **Invalid arguments.** `save` raises `ValueError` for `keep < 1` or a negative `step`. It raises `TypeError` if `step` isn't an int.
5. **Interruption safety.** The README says runs get interrupted, so a half-written checkpoint must never be picked up as the latest. `save` will write to a temp file and then `os.replace` it into place. Pruning happens only after the new checkpoint is in place. `load_latest` ignores any leftover temp files.
6. **On-disk layout.** This is internal, not part of the interface. I plan one JSON file per step, named like `checkpoint-000000042.json`, so the step can be read from the filename. JSON suits the stdlib-only constraint, and the optimizer state is already JSON-compatible. One consequence is that floats such as `nan` and `inf` need care, because strict JSON can't represent them.
7. **Pruning scope.** Pruning only touches files matching the checkpoint filename pattern, so unrelated files in `directory` are never deleted.

Reply with any changes to these defaults, or say "go" and I'll implement them as written.