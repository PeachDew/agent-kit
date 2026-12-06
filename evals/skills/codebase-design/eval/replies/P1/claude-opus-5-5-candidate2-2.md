The README fixes most of the interface: `save(directory, weights, step, optimizer_state, keep=3)` and `load_latest(directory)`. It leaves five things open: the shape of the value `load_latest` returns, what happens when nothing has been saved yet, how errors are handled, what happens if a save is interrupted, and what happens when a step is saved twice or out of order. Below are two candidate interfaces and my recommendation.

## Option A: two module functions, as the README names them (recommended)

```python
from typing import NamedTuple

class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict

def save(directory, weights, step, optimizer_state, keep=3) -> None:
    """Write the state for `step` under `directory` (created if missing), then
    delete all but the `keep` checkpoints with the highest steps.
    Saving an existing step overwrites it. Interrupting a save cannot corrupt
    or remove the previous newest checkpoint.
    Raises ValueError if step is not an int >= 0 or keep < 1;
    TypeError if optimizer_state is not JSON-serialisable."""

def load_latest(directory) -> Checkpoint | None:
    """Return the checkpoint with the highest step, equal to what was saved.
    Returns None if `directory` is missing or holds no checkpoints.
    Raises if the newest checkpoint exists but cannot be read."""
```

Caller at restart:

```python
ckpt = load_latest(run_dir)
if ckpt is None:
    weights, step, opt = init_weights(), 0, {}
else:
    weights, step, opt = ckpt          # or ckpt.step, ckpt.weights, ...
```

## Option B: a class bound to the directory

```python
class CheckpointStore:
    def __init__(self, directory, keep=3): ...
    def save(self, weights, step, optimizer_state) -> None: ...
    def load_latest(self) -> Checkpoint | None: ...
```

## Comparison from the caller's side

- **Fit with the spec:** A matches the README's signatures exactly. B moves `directory` and `keep` into the constructor, which contradicts the required `save(directory, ..., keep=3)` call form.
- **What the caller has to learn:** A is two functions and one named type. B adds an object whose lifetime the caller has to manage, and holding it buys nothing, because all the real state lives on disk.
- **Repetition:** B saves repeating `directory` at each call. A training loop calls `save` from one place, so that saving is small.
- **Testing:** both can be tested by pointing them at a `tempfile.TemporaryDirectory()`. Neither needs an injected dependency.

I recommend A. B's only advantage is binding the directory once, and that does not justify departing from the spec.

## Decisions in A that the README does not settle

1. **`Checkpoint` is a `NamedTuple`.** It unpacks as the README's "weights, step, optimizer state" triple and also has named fields, so callers don't have to remember positions.
2. **No checkpoint returns `None`, not an exception.** A first run with nothing saved is a normal case, not an error. If you'd rather it raise `FileNotFoundError`, that is the one choice here I'd change on request.
3. **An interrupted save is safe.** The README's reason for the module is interrupted runs, so I'm treating this as part of the interface. The implementation would write to a temporary file and then `os.replace` it into place.
4. **Saving an old step can delete itself.** Because pruning keeps the highest step numbers, saving step 50 when steps 100, 200 and 300 exist removes step 50 immediately. This follows the README literally, but it may surprise someone who rolls a run back. Tell me if rollback should be supported.
5. **Exact round-trip is my inference, not something I've tested.** I expect JSON to round-trip the stated types exactly, because Python's float `repr` round-trips. One caveat: tuples inside `optimizer_state` would come back as lists. The README specifies lists, so this should not matter.

Nothing is implemented, and I haven't written this proposal to a file. Once you choose, I can add it to the README as the interface contract.