## Proposed public interface for `checkpoints.py`

```python
from pathlib import Path
from typing import Any, NamedTuple

Weights = dict[str, list[float]]
OptimizerState = dict[str, Any]   # JSON-compatible values only


class Checkpoint(NamedTuple):
    weights: Weights
    step: int
    optimizer_state: OptimizerState


def save(
    directory: str | Path,
    weights: Weights,
    step: int,
    optimizer_state: OptimizerState,
    keep: int = 3,
) -> None: ...


def load_latest(directory: str | Path) -> Checkpoint: ...
```

### Decisions and assumptions

The README fixes the `save` signature and the `load_latest` name. Everything below is my proposal, so please check it.

1. **Return type of `load_latest`.** The README says it "returns the weights, the step and the optimizer state" without a shape. I propose a `Checkpoint` named tuple. It unpacks like a plain tuple (`weights, step, opt = load_latest(d)`) and also allows `.step`. A plain tuple is the alternative.
2. **`save` returns `None`.** Returning the written path would be a small addition, but the README doesn't ask for it.
3. **`directory` accepts `str | Path`.** `save` creates it if missing. This is my assumption, since the README doesn't say.
4. **Errors (not specified in the README, so these are my choices):**
   - `load_latest` on a missing or empty directory raises `FileNotFoundError`. Returning `None` would force every caller to handle a "fresh start" case, but it is the better fit if callers treat "no checkpoint" as normal. A fresh run is the common case right after the first launch, so you may prefer `None`.
   - `save` raises `ValueError` for `step < 0` or `keep < 1`.
   - `save` raises `TypeError` or `ValueError` if `optimizer_state` is not JSON-serializable. This is checked before anything is written.
5. **Same step saved twice.** I assume a later `save` at the same step overwrites the earlier one. The README doesn't say.
6. **Storage format (internal, not part of the interface).** I'd use one JSON file per step with the step zero-padded in the filename, written to a temp file and then renamed with `os.replace`. A crash mid-save then can't leave a corrupt "latest" checkpoint, which matters because the README's purpose is surviving interruptions. Pruning would run only after the new file is in place.
7. **JSON round-trip limits.** "Equal to what was saved" holds for floats and the listed types. `NaN` and `inf` weights would need explicit handling, because strict JSON can't represent them. Python's `json` module accepts them by default, but the output isn't portable. Tuples would also come back as lists.

### Questions that change the design

- Should `load_latest` on an empty directory raise or return `None`? (Item 4)
- Is a `Checkpoint` named tuple acceptable, or do you want a plain tuple? (Item 1)

I haven't written any code or created `checkpoints.py`.