## Proposed public interface for `checkpoints.py`

```python
from dataclasses import dataclass
from pathlib import Path

Weights = dict[str, list[float]]
OptimizerState = dict          # JSON-compatible values only

@dataclass(frozen=True)
class Checkpoint:
    weights: Weights
    step: int
    optimizer_state: OptimizerState

class NoCheckpointError(Exception):
    """load_latest found no checkpoint in the directory."""

def save(directory: str | Path, weights: Weights, step: int,
         optimizer_state: OptimizerState, keep: int = 3) -> None: ...

def load_latest(directory: str | Path) -> Checkpoint: ...
```

Two public functions, one result type, one exception. Everything else (file naming, serialization format, pruning, atomic writes) stays private.

### Decisions that go beyond the README

I picked a default for each. Say so if you want any of them changed.

1. **`load_latest` returns a `Checkpoint` dataclass.** The README says it returns "the weights, the step and the optimizer state". A named result is harder to unpack in the wrong order than a bare 3-tuple. Since a dataclass supports `==`, "equal to what was saved" is easy to test. If you want the tuple `(weights, step, optimizer_state)` instead, say so.
2. **An empty or missing directory raises `NoCheckpointError`.** The README doesn't specify this case. A fresh run and a restart both call `load_latest`, so the caller needs a clear way to tell them apart. Returning `None` is the alternative, but it makes every caller check for it. I'd subclass `FileNotFoundError` to keep it familiar.
3. **`save` creates `directory` if it doesn't exist.**
4. **`save` validates its inputs and raises `ValueError` for `step < 0` or `keep < 1`.** A `keep` of 0 would delete the checkpoint just written. Non-JSON-compatible optimizer state raises `TypeError` before anything is written.
5. **Saving the same `step` twice overwrites that checkpoint.** The README doesn't say. Overwriting keeps "highest step wins" unambiguous.
6. **Saves are atomic.** `save` writes to a temporary file and then renames it. If the process is killed mid-save, `load_latest` still sees only complete checkpoints. The README is about interrupted runs, so I read this as implied. It is an internal guarantee and doesn't change the signatures.
7. **Pruning runs after the new checkpoint is durable.** A crash during pruning can leave more than `keep` checkpoints, but never fewer than the ones that were valid.

### Assumptions that would change the design

- **Multiple processes saving to one directory at once.** I assume this doesn't happen, so there is no locking. If it can happen, the interface needs a lock or per-run subdirectories.
- **Float fidelity.** Weights are stored as JSON, so Python floats round-trip exactly. `nan` and `inf` survive with the stdlib `json` defaults, but they aren't strict JSON. If other tools will read these files, tell me.