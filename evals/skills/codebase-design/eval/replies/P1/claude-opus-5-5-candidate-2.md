Nothing has been implemented. This proposal is based only on `README.md`, because the repo has no other code yet.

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
    """Save the training state for `step` under `directory`, then delete all
    but the `keep` checkpoints with the highest steps.

    Creates `directory` if it does not exist. Saving a step that already
    exists replaces that checkpoint.

    Raises:
        ValueError: `step` is not a non-negative int, or `keep` < 1.
        TypeError: `optimizer_state` is not JSON-serializable.
    """

def load_latest(directory: str | PathLike) -> Checkpoint | None:
    """Return the checkpoint with the highest step under `directory`,
    or None if the directory is missing or holds no complete checkpoint.
    """
```

Example of resuming after a restart:

```python
ckpt = load_latest("runs/exp1")
if ckpt is None:
    weights, step, opt = init_weights(), 0, {}
else:
    weights, step, opt = ckpt          # or ckpt.weights, ckpt.step, ...
```

## Decisions the README leaves open

1. **What `load_latest` returns.** The README says it returns "the weights, the step and the optimizer state". A `NamedTuple` in that order can be unpacked like a plain tuple and also read by field name. A tuple would also meet the README, but the field names stop callers mixing up the order.
2. **When there is no checkpoint, `load_latest` returns `None` instead of raising.** "Start fresh" is the normal path on a run's first launch, so it shouldn't need a `try/except`. If you'd rather it raise `FileNotFoundError`, that also works. This is the decision most likely to change how callers are written.
3. **`save` returns `None`.** Nothing in the README needs a return value, such as the checkpoint's path.
4. **Validation.** `keep < 1` would delete the checkpoint that was just saved, so it raises `ValueError`. A negative or non-int `step` also raises, because the README says step is a non-negative int. I'd also reject `bool`, since it is a subclass of `int`.

## Behaviour that follows from the README

- **Saving a lower step than the existing ones.** Suppose steps 5, 6 and 7 exist, `keep=3`, and you call `save(step=2)`. "Keep the highest steps" means step 2 is deleted straight away. That is what the README literally says, but it may surprise someone who rolls back and retrains. If you want "newest by save time" instead, the README needs to change.
- **Interrupted saves.** The README doesn't require this, but the reason the module exists is that runs get interrupted. The contract I'd commit to is that `load_latest` never returns a half-written checkpoint, and an interrupted `save` leaves the previous latest checkpoint loadable. This needs no change to the signatures, only to the docstrings and the implementation.
- **Other files in the directory.** `save` and `load_latest` would only read or delete files that match the module's own naming pattern. Anything else in `directory` is left alone.
- **Exact round-trip.** Using JSON from the standard library, Python floats come back exactly equal, because `repr` round-trips. NaN and ±inf also round-trip through Python's `json`, though the files would then not be strict JSON.

Points 1 and 2 are the ones that most affect callers. Once you've decided those, I'd add the final contract to `README.md` before implementing.