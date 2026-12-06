## Proposed public interface for `checkpoints.py`

```python
from typing import Any, NamedTuple

class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]   # JSON-compatible values only

class NoCheckpointError(FileNotFoundError):
    """load_latest found no checkpoint under the directory."""

def save(
    directory: str | os.PathLike,
    weights: dict[str, list[float]],
    step: int,
    optimizer_state: dict[str, Any],
    keep: int = 3,
) -> None: ...

def load_latest(directory: str | os.PathLike) -> Checkpoint: ...
```

`save` and `load_latest` match the README signatures. `Checkpoint` and `NoCheckpointError` are my additions.

**Decisions that need your confirmation**

1. **Return type of `load_latest`.** The README says it "returns the weights, the step and the optimizer state". I chose a `NamedTuple`. It unpacks as `weights, step, opt = load_latest(d)` and also allows `.step`. A plain 3-tuple would work as well.
2. **Empty or missing directory.** The README doesn't say what `load_latest` does here. I propose raising `NoCheckpointError`, a subclass of `FileNotFoundError`. A fresh run would then catch it to start from scratch. Returning `None` is the alternative, but it silently breaks tuple unpacking.
3. **Invalid input.** `save` raises `ValueError` for `keep < 1` and for `step < 0`. It raises `TypeError` or `ValueError` if the optimizer state isn't JSON-serializable. All of these checks run before anything is written, so a failed save leaves the directory untouched.
4. **Saving a step that already exists.** I propose that it overwrites that checkpoint. The README is silent on this.
5. **Directory creation.** `save` creates `directory` if it is missing, including parent directories.

**Behaviour I'll commit to in the implementation, not visible in the signatures**

- **Crash safety.** A checkpoint is written to a temporary file and then renamed into place (`os.replace`). An interruption mid-save can't leave a half-written file that `load_latest` would pick up. This matters because the README's whole motivation is interrupted runs.
- **Pruning order.** `save` writes the new checkpoint first and prunes afterward, so a crash never leaves fewer than the previous checkpoints.
- **Storage format.** One JSON file per checkpoint, named with a zero-padded step (for example `ckpt-000000042.json`), which keeps the format standard-library only. Non-checkpoint files in the directory are ignored and never deleted.
- **Float round-trip.** JSON round-trips Python floats exactly. `nan` and `inf` are the exception: they aren't valid JSON, but Python's `json` module writes and reads them by default. I'd leave that default, so weights containing them still compare equal after loading only if you don't compare `nan` with `==`.

I haven't implemented anything. Tell me which of the five decisions you want changed, or confirm and I'll implement it.