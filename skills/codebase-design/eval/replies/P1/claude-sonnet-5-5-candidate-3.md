## Proposed interface for `checkpoints.py`

Nothing has been written. The repo contains only `AGENTS.md` and `README.md`.

```python
from typing import NamedTuple

class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict          # JSON-compatible values

def save(directory, weights, step, optimizer_state, keep=3) -> None: ...
def load_latest(directory) -> Checkpoint | None: ...
```

`directory` is a `str` or `os.PathLike`.

### Contract

**`save`**
- Writes the state for `step` under `directory`, creating the directory if it is missing.
- It is atomic. A process killed mid-save leaves the previous checkpoints intact and never a half-written newest one. This is the main reason the module exists, so it belongs in the interface.
- Saving a `step` that already exists replaces that checkpoint.
- After the call, only the `keep` highest steps remain. Files in `directory` that are not checkpoints are never touched.
- Raises `ValueError` if `step` is not an int `>= 0` (`bool` is rejected) or `keep < 1`.
- Raises `TypeError` or `ValueError` if `weights` or `optimizer_state` can't be stored as described in the README. The check runs before anything is written or deleted.

**`load_latest`**
- Returns the `Checkpoint` with the highest step, equal to what was saved.
- Reads only from disk, so it works from a new process.
- Returns `None` if `directory` is missing or holds no checkpoint.

### Decisions and assumptions to confirm

1. **Empty directory returns `None`, not an error.** The README doesn't say. A first run, where nothing exists yet, is the normal case for "resume if possible", so it is a defined result. This is my inference. If you prefer an exception, that's a one-line change.
2. **Named result instead of a tuple.** The README says "returns the weights, the step and the optimizer state", which could mean a plain tuple. `NamedTuple` still unpacks as `w, s, o = load_latest(d)` (unless it returns `None`), but its fields are named.
3. **Saving a step lower than the newest `keep` steps.** The README's rule ("the `keep` highest steps remain") means that save is deleted immediately. I'd follow the rule literally and document it. The alternative is to raise an error.
4. **Two functions, no class.** I considered `Checkpointer(directory, keep)` with `.save` and `.load_latest`. It would hold `directory` and `keep` once, but the README fixes the function signatures and nothing varies across a seam. The class would be a pass-through, so I'm not proposing it.
5. **File format and layout are private.** Likely JSON files named by zero-padded step, but callers don't depend on that. JSON also satisfies the stdlib-only rule.

Should I implement this as written, or change any of the decisions above first?