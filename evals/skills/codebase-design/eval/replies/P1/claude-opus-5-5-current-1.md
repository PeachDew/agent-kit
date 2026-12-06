I've only read the README; no code exists yet. The README fixes both function names and `save`'s parameters. My proposal fills in what it leaves open.

## Proposed interface

```python
# checkpoints.py
from os import PathLike
from typing import Any, NamedTuple

class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]

def save(
    directory: str | PathLike,
    weights: dict[str, list[float]],
    step: int,
    optimizer_state: dict[str, Any],
    keep: int = 3,
) -> None:
    """Save the state for `step` under `directory`, then keep only the
    `keep` checkpoints with the highest steps.

    Creates `directory` if it is missing. Saving a step that already exists
    replaces that checkpoint. An interrupted save never leaves a partial
    checkpoint that load_latest would return. Older checkpoints are removed
    only after the new one is fully written. Files that save did not create
    are never touched.

    Raises ValueError if step < 0 or keep < 1.
    Raises TypeError if step is not an int, or if weights or optimizer_state
    cannot be stored and read back as equal values.
    """

def load_latest(directory: str | PathLike) -> Checkpoint:
    """Return the checkpoint with the highest step, equal to what was saved.

    Raises FileNotFoundError if `directory` has no checkpoints.
    """
```

Resuming a run would look like this:

```python
try:
    weights, step, opt = load_latest(ckpt_dir)
except FileNotFoundError:
    weights, step, opt = init_weights(), 0, {}
```

## Choices the README leaves open

1. **Return type is a `NamedTuple`.** The README says `load_latest` "returns the weights, the step and the optimizer state". A `NamedTuple` lets callers unpack it in that order, and the fields can still be read by name.
2. **No checkpoint raises `FileNotFoundError`.** Returning `None` instead would break the unpacking above with an unclear `TypeError`. Raising follows what `open()` does.
3. **`keep < 1` raises `ValueError`.** With `keep=0`, the checkpoint just saved would be deleted right away.
4. **Data that wouldn't round-trip raises `TypeError` when saving.** The README promises loaded data "equal to what was saved". Some values look JSON-compatible but change on the way back:
   - non-string dict keys such as `{1: ...}` come back as `"1"`
   - tuples come back as lists

   I'd reject these at save time rather than return different data later.
5. **Saving an existing step overwrites it.** A run that crashed after saving step N will save step N again when it resumes.
6. **`save` returns `None`.** Nothing in the README needs a return value.

## Assumptions and a consequence of the README's wording

- **One writer per directory at a time.** Two processes saving to the same directory at once is not covered. If you need that, the design needs a lock.
- **Cleanup goes by step number, not by when a checkpoint was saved.** The README defines "newest" as "the highest step numbers". So if steps 10, 20 and 30 exist with `keep=3`, saving step 5 removes it as soon as it is written. I'd follow the README as written. The alternative is to raise an error when a save would be removed immediately. If runs ever restart from an earlier step on purpose, this choice matters.
- **The file format is internal.** The plan is one JSON file per step, which keeps it to the standard library. It isn't part of the interface, so it can change later.

Once you settle these, I'll add the decisions to the README before implementing.