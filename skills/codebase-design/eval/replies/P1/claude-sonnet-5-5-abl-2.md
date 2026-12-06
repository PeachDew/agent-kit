## Proposed public interface for `checkpoints.py`

```python
from dataclasses import dataclass
from pathlib import Path
from typing import Any

@dataclass(frozen=True)
class Checkpoint:
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]   # JSON-compatible values only

class NoCheckpointError(LookupError):
    """Raised by load_latest when the directory holds no valid checkpoint."""

def save(directory: str | Path, weights: dict[str, list[float]], step: int,
         optimizer_state: dict[str, Any], keep: int = 3) -> Path:
    """Write the checkpoint for `step`, then delete all but the `keep` highest-step ones.
    Returns the path of the file written."""

def load_latest(directory: str | Path) -> Checkpoint:
    """Return the checkpoint with the highest step."""
```

Only `save`, `load_latest`, `Checkpoint` and `NoCheckpointError` are public. Everything else is underscore-prefixed.

### Decisions I'm proposing where the README is silent

1. **Return type of `load_latest`:** a `Checkpoint` dataclass, not a bare tuple. The README says it returns "the weights, the step and the optimizer state". A named result avoids mixing up the two dicts. It also unpacks if you add `astuple`. If you prefer a plain `(weights, step, optimizer_state)` tuple, say so.
2. **Empty or missing directory:** `load_latest` raises `NoCheckpointError`. Returning `None` would make a fresh start and a failed load look the same. A restart loop can catch the error to start from scratch.
3. **Creating the directory:** `save` creates `directory` if it is missing, including parents.
4. **Validation:** `save` raises `ValueError` for `step < 0` or `keep < 1`, and `TypeError` for a non-int `step`. `keep=0` would delete the checkpoint just written.
5. **Saving a step that already exists:** it replaces the existing checkpoint. Pruning is by step number, not by write time.
6. **Interrupted writes:** the README says runs are interrupted. `save` should write to a temporary file in the same directory and then `os.replace` it into place, so a crash never leaves a truncated "latest" file. Leftover temp files are ignored by `load_latest` and cleaned up by `save`. This is an implementation constraint, but it determines the guarantee the interface can promise.
7. **On-disk format:** one JSON file per checkpoint, named `checkpoint-<step zero-padded>.json`. Only files matching that pattern count as checkpoints, so `save`'s pruning never deletes unrelated files in `directory`. The name is internal, and callers shouldn't depend on it.
8. **Float round-trip:** JSON round-trips Python floats exactly (`repr` shortest form). `nan` and `inf` are not valid JSON. I'd have `save` reject them with `ValueError` by passing `allow_nan=False`, rather than writing files other tools can't read. This is the one place the spec's "equal to what was saved" could be at risk, so tell me if you need them supported.

### Assumptions that would change the plan if wrong

- One writer per directory. There is no locking, so concurrent `save` calls to the same directory are unsupported.
- Weights are small enough to hold in memory and store as JSON text. If they are large, a binary format would be needed, but that still fits the standard library (`array`, `struct`).

Tell me which of the decisions above to change, then I'll implement it.