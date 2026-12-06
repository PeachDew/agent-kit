The README gives no existing `checkpoints.py`, so this is a proposal only. I haven't written any code.

```python
# checkpoints.py  (standard library only)
from dataclasses import dataclass
from pathlib import Path
from typing import Any

Weights = dict[str, list[float]]
OptimizerState = dict[str, Any]   # JSON-compatible values only


@dataclass(frozen=True)
class TrainingState:
    weights: Weights
    step: int
    optimizer_state: OptimizerState


class NoCheckpointError(FileNotFoundError):
    """load_latest found no checkpoint under the directory."""


def save(
    directory: str | Path,
    weights: Weights,
    step: int,
    optimizer_state: OptimizerState,
    keep: int = 3,
) -> None: ...


def load_latest(directory: str | Path) -> TrainingState: ...
```

**Signature**
- `save` matches the README exactly. `load_latest` returns a `TrainingState` instead of a bare tuple. The README says it returns "the weights, the step and the optimizer state" but doesn't fix the order or type, so a named result avoids order mix-ups. If you want a plain tuple `(weights, step, optimizer_state)`, that is a one-line change.

**Behaviour the README leaves open (my proposed defaults)**
1. **Empty or missing directory:** `load_latest` raises `NoCheckpointError`. A fresh run must be able to tell "nothing to resume" from a real state, and returning `None` makes callers unpack-crash. A caller can do `try: load_latest(d) except NoCheckpointError: start fresh`.
2. **Directory creation:** `save` creates `directory` (with parents) if it is missing.
3. **Validation:** `save` raises `ValueError` for `step < 0` or `keep < 1`, and `TypeError` for a non-int `step`. Non-JSON-compatible optimizer state raises `TypeError` before anything is written.
4. **Re-saving an existing step:** it overwrites that checkpoint.
5. **Pruning order:** prune by highest step number, not by modification time, as the README specifies. It runs after the new checkpoint is fully written, so a crash mid-save never leaves fewer than the previous good checkpoints.
6. **Interrupted writes:** the README says runs get interrupted, so a save must not leave a half-written file that `load_latest` picks as newest. I propose writing to a temp file in the same directory, then `os.replace` into its final name. `load_latest` ignores temp files. I'd flag this as an addition the README implies but doesn't state.
7. **Storage format (internal, not part of the interface):** one JSON file per checkpoint, e.g. `ckpt-{step:012d}.json`, holding weights, step and optimizer state. JSON round-trips floats exactly in Python and keeps to the standard library. Non-finite floats (`nan`, `inf`) are a gap: Python's `json` writes them as non-standard tokens, so I'd either allow them or reject them. I lean toward allowing them, since diverged weights are exactly when you'd want a checkpoint, but this is your call.
8. **Foreign files:** files in `directory` that don't match the checkpoint name pattern are never read or deleted.

**Assumptions that would change the design if wrong**
- One writer per directory. I'm not proposing file locking, so concurrent saves to the same directory are unsupported.
- Weights are small enough for JSON to be acceptable. For large tensors a binary format would be better, but the README specifies lists of floats.

Tell me whether you want the tuple return and which `nan`/`inf` policy, and I'll implement it.