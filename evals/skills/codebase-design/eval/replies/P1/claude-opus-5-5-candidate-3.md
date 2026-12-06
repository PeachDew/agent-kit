Nothing is implemented yet: the repo holds only `README.md` and `AGENTS.md`. The README fixes two signatures, `save(directory, weights, step, optimizer_state, keep=3)` and `load_latest(directory)`. It doesn't say what they return, how they fail, or what happens at the edges. Below is my proposal; the README doesn't decide any of the choices marked as mine.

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
    but the `keep` checkpoints with the highest step numbers.

    Creates `directory` if it doesn't exist. Saving a step that already
    exists overwrites it. If the process dies partway through a save,
    load_latest never sees the half-written checkpoint, and no older
    checkpoint is deleted until the new one is fully on disk.

    Raises:
        ValueError: step is negative, or keep < 1.
        TypeError: step is not an int (bool is rejected), weights is not
            dict[str, list[float]], or optimizer_state holds values that
            would not come back unchanged from JSON (tuples, sets,
            non-str dict keys, arbitrary objects).
    """

def load_latest(directory: str | PathLike) -> Checkpoint | None:
    """Return the checkpoint with the highest step under `directory`, or
    None if there are none (including when `directory` doesn't exist).

    Ignores files in `directory` that save() did not write.
    """
```

Typical use when resuming a run:

```python
ckpt = load_latest(ckpt_dir)
if ckpt is None:
    weights, step, opt = init_weights(), 0, {}
else:
    weights, step, opt = ckpt          # also available as ckpt.step, etc.
```

## Decisions behind it

1. **`Checkpoint` as a `NamedTuple`.** It unpacks in the order the README gives (weights, step, optimizer state) and also lets callers use names. It is the only addition to the public surface. A plain tuple would also meet the README.
2. **`None` when there is nothing to load, not an exception.** The main caller is "resume if possible, otherwise start fresh," and `None` keeps that to an `if` instead of a `try`. The cost: `weights, step, opt = load_latest(d)` fails with an unclear `TypeError` on an empty directory. If you'd rather it fail loudly, I'd raise `FileNotFoundError` instead.
3. **Strict input checks in `save`.** "Equal to what was saved" breaks without warning for some inputs. JSON turns tuples into lists and `{1: ...}` into `{"1": ...}`. I'd reject those inputs at save time rather than return different data at load time. Python's `json` round-trips floats exactly, including NaN and inf, so float weights are safe.
4. **The crash-safety guarantee belongs in the interface, not only in the implementation.** The README's reason for this module is interrupted runs, so a crash in the middle of `save` is the expected case. The planned mechanism: write to a temp file, `fsync`, then `os.replace`.
5. **`save` returns `None`.** Returning the file path would expose the on-disk layout. Nothing in the README needs it.

## Assumptions that would change the design if wrong

- **Only one process writes to a directory at a time.** Two concurrent writers would need file locking. I'd leave that out unless you need it.
- **Saving a lower step than the existing ones is allowed, even though the new save can be deleted at once.** With `keep=3` and steps 5, 6, 7 on disk, `save(..., step=1)` writes step 1 and then deletes it. That follows the README's rule ("highest step numbers remain"), but it may surprise a caller who rewound training. The alternatives are raising `ValueError` or keeping the most recently saved checkpoints instead. Both contradict the README as written, so I've kept the README's rule.

Tell me which of decisions 2 and 3 to change, if any, and I'll implement it.