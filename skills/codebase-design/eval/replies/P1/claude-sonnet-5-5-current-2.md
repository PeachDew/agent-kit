## Proposed interface for `checkpoints.py`

```python
from dataclasses import dataclass
from os import PathLike

@dataclass(frozen=True)
class Checkpoint:
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict          # JSON-compatible values

class NoCheckpointError(FileNotFoundError):
    """load_latest found no checkpoint under the directory."""

def save(directory: str | PathLike, weights: dict[str, list[float]],
         step: int, optimizer_state: dict, keep: int = 3) -> None: ...

def load_latest(directory: str | PathLike) -> Checkpoint: ...
```

Nothing else is public. File format, naming, and pruning stay private behind these two functions.

### Decisions to confirm

| Question | Proposal | Basis |
|---|---|---|
| Return type of `load_latest` | `Checkpoint` dataclass, so callers can't mix up the three fields | My choice. The README only says it "returns" the three parts. A plain `(weights, step, optimizer_state)` tuple also fits. |
| Empty or missing directory | Raise `NoCheckpointError` (a `FileNotFoundError` subclass) | The README is silent. Returning `None` would force every caller to check for it. |
| `save` creates `directory` if missing | Yes | The README is silent. |
| Saving a step that already exists | Overwrite it | The README is silent. This is the natural result of a restart that replays a step. |
| Invalid input | `ValueError` for `step < 0` or `keep < 1`. `TypeError` or `ValueError` if `optimizer_state` is not JSON-serializable | The README defines step as a non-negative int. `keep < 1` would delete the checkpoint just written. |
| Pruning when the new step is lower than `keep` existing ones | Prune by highest step, so the new checkpoint can delete itself | This follows the README rule literally ("highest step numbers remain"). It is an odd edge case. |

### Assumption that affects the design

Since runs are interrupted, a crash in the middle of `save` must not corrupt the newest checkpoint or make `load_latest` fail. The README doesn't require this, so it is my inference. I'd cover it by writing to a temporary file and renaming it atomically, and by having `load_latest` ignore leftover temporary files. This doesn't change the interface, but it does change the implementation.

I haven't implemented anything. Tell me which of the decisions above you want changed, then I'll implement.