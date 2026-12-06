This is a proposal only. I haven't written any files. The README fixes the two function signatures; everything marked **Decision** is my choice where the README is silent, and you can change any of them.

## Proposed interface

```python
"""Save training state periodically and resume from the newest save."""

from typing import Any

Weights = dict[str, list[float]]
OptimizerState = dict[str, Any]   # JSON-compatible values only


def save(
    directory: str | os.PathLike,
    weights: Weights,
    step: int,
    optimizer_state: OptimizerState,
    keep: int = 3,
) -> None:
    """Save the state for `step` under `directory`, then keep only the `keep`
    checkpoints with the highest steps.

    Creates `directory` if it does not exist. Saving a step that already has a
    checkpoint replaces it.

    Raises:
        ValueError: `step` is negative, or `keep` < 1.
        TypeError: `step` is not an int (bool rejected), or the state cannot be
            stored without changing (e.g. non-str dict keys, non-JSON values).
    """


def load_latest(
    directory: str | os.PathLike,
) -> tuple[Weights, int, OptimizerState]:
    """Return (weights, step, optimizer_state) from the checkpoint with the
    highest step under `directory`.

    Raises:
        FileNotFoundError: `directory` is missing or holds no checkpoints.
    """
```

A resume looks like this:

```python
try:
    weights, step, opt = checkpoints.load_latest(ckpt_dir)
except FileNotFoundError:
    weights, step, opt = init_weights(), 0, {}
```

## Decisions

1. **`load_latest` returns a plain tuple** in the README's order (weights, step, optimizer state). That's the smallest thing that meets the spec.
2. **No checkpoint means `FileNotFoundError`, not `None`.** If the directory path has a typo, returning `None` would quietly restart training from step 0. Raising makes the caller choose to start fresh.
3. **`keep < 1` raises `ValueError`.** With `keep=0`, `save` would delete the checkpoint it just wrote.
4. **State that JSON would change is rejected, not converted.** JSON is the natural stdlib format for this data. But `json.dumps` silently turns `{1: ...}` into `{"1": ...}` and tuples into lists. Either would break the README's "equal to what was saved". I'd raise `TypeError` for non-str keys and tuples rather than return something different. Python floats, including `nan` and `inf`, round-trip exactly through `json`.
5. **Saving the same step twice overwrites** the earlier checkpoint instead of raising. A run that restarts and re-reaches a saved step will do this as a matter of course.

## Assumptions to flag

- **A save may be interrupted partway.** The README says runs get interrupted, so I'd write each checkpoint to a temporary file, `os.replace` it into place, and prune old checkpoints only afterwards. A crash mid-save would then leave the earlier checkpoints intact. This affects behaviour, not the signatures, but it's the main reason to get the implementation right.
- **One writer per directory.** Two processes saving to the same directory at once could prune each other's checkpoints. I don't plan to lock against that.
- **Only files named `step-<number>.json` are treated as checkpoints.** Anything else in the directory is never read or deleted. The filename is internal; it isn't part of the interface.

Once you confirm or change these, I'll implement them and add the decisions to the README's "Required behaviour" section.