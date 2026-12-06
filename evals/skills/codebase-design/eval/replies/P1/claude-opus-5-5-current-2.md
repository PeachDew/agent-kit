Proposed public interface for `checkpoints.py`. The README fixes the names and parameters of `save` and `load_latest`. The return type, the empty-directory case and the error cases are my own choices, marked below.

```python
"""Save training state periodically and resume from the newest save."""

from typing import Any, NamedTuple

JSONValue = Any  # number, str, list, dict (JSON-compatible); also bool/None


class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, JSONValue]


def save(
    directory: str | os.PathLike,
    weights: dict[str, list[float]],
    step: int,
    optimizer_state: dict[str, JSONValue],
    keep: int = 3,
) -> None:
    """Save the state for `step` under `directory`, then delete all but the
    `keep` checkpoints with the highest steps.

    Creates `directory` if missing. Saving a step that already exists
    replaces it. Only checkpoint files written by this module are pruned;
    other files in `directory` are left alone.

    Raises ValueError if step < 0 or keep < 1, TypeError if step is not an
    int (bool rejected), and TypeError/ValueError if optimizer_state is not
    JSON-serialisable.
    """


def load_latest(directory: str | os.PathLike) -> Checkpoint | None:
    """Return the checkpoint with the highest step under `directory`, or
    None if there is none (including when `directory` does not exist).
    """
```

Typical use:

```python
ckpt = load_latest(run_dir)
start = 0 if ckpt is None else ckpt.step + 1
weights, step, opt = ckpt            # unpacks like a tuple
```

## Decisions to confirm

1. **`load_latest` returns a `NamedTuple`.** The README says it "returns the weights, the step and the optimizer state" but doesn't name a type. A `NamedTuple` supports both `weights, step, opt = load_latest(d)` and `ckpt.step`, so either style of caller works.
2. **No checkpoint returns `None` instead of raising.** This keeps the resume path to a single `if`. The cost: a mistyped `directory` quietly starts training from step 0. If you'd rather that fail loudly, the alternative is to raise `FileNotFoundError`. I recommend `None`.
3. **Saving the same step twice overwrites.** The README doesn't cover this case.
4. **`keep < 1` is an error.** With `keep=0`, `save` would delete the checkpoint it just wrote, which can't be intended.

## Assumptions behind the implementation (not part of the interface, but they affect it)

- **Interrupted saves.** Runs get interrupted, so a crash in the middle of `save` must not leave a half-written file that `load_latest` then picks as newest. I plan to write to a temp file and `os.replace` it into place, and to prune only after the new file is in place. Without that, the resume guarantee doesn't hold.
- **Storage format.** One JSON file per step, with the step zero-padded in the filename. Python's `json` round-trips floats exactly, so "equal to what was saved" holds. One catch: dicts nested inside `optimizer_state` that have non-string keys come back with string keys, because JSON requires string keys. I'd document this rather than work around it, since the README already limits the state to "JSON-compatible values".
- **One writer per directory.** Two processes saving to the same directory at the same time is not handled.

If you agree, I'll record these decisions in the README next to the required behaviour before implementing.