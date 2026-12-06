Two candidate interfaces follow. The README fixes the names and the `save` arguments. It leaves open what `load_latest` returns and what happens when nothing has been saved yet, so that is where the two candidates differ.

## Option A: plain tuple, error when empty

```python
def save(directory: str | os.PathLike, weights: dict[str, list[float]], step: int,
         optimizer_state: dict, keep: int = 3) -> None:
    """Write the checkpoint for `step`, then delete all but the `keep` highest steps."""

def load_latest(directory) -> tuple[dict[str, list[float]], int, dict]:
    """Return (weights, step, optimizer_state) of the highest step.
    Raises FileNotFoundError if the directory holds no checkpoints."""
```

## Option B: named result, `None` when empty (recommended)

```python
class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict

def save(directory: str | os.PathLike, weights: dict[str, list[float]], step: int,
         optimizer_state: dict, keep: int = 3) -> None:
    """Write the checkpoint for `step` atomically, then delete all but the `keep`
    highest steps. Raises ValueError if step < 0 or keep < 1."""

def load_latest(directory) -> Checkpoint | None:
    """Return the checkpoint with the highest step, or None if there is none
    (including when the directory does not exist)."""
```

## How the two compare for a caller

The typical caller is a training script's startup code:

```python
# A
try:
    weights, step, opt = load_latest(d)
except FileNotFoundError:
    weights, step, opt = init(), 0, {}

# B
ckpt = load_latest(d)
weights, step, opt = ckpt if ckpt else (init(), 0, {})
```

- **"No checkpoint yet" is the normal first-run case, not a failure.** Option A makes every caller write the same `try/except`. A `FileNotFoundError` can also come from a real problem (a wrong path), and the caller can't tell the two apart. Option B makes the empty case a defined result, and real I/O errors still raise.
- **Naming the three parts.** A `NamedTuple` still unpacks like A's tuple, so it reads the same at the call site, and `ckpt.step` is available when only one part is needed. Mixing up the order of `step` and `optimizer_state` is harder.
- **Same surface size.** B adds one small type and nothing else. Both match the README's signatures.

I didn't use a `CheckpointStore(directory, keep)` class. It conflicts with the module-level `save`/`load_latest` the README specifies, and nothing yet varies enough to need it.

## Contract details I've assumed (flag any that are wrong)

1. **Interrupted saves.** A save interrupted part-way (the README's main scenario) must never leave a corrupt "latest" checkpoint. The plan is to write to a temporary file in the same directory, then `os.replace` it into place. `load_latest` ignores leftover temporary files and any unrelated files in the directory.
2. **Saving the same step twice overwrites** the earlier checkpoint for that step.
3. **Saving a step lower than existing ones is allowed.** Pruning keeps the `keep` highest steps, so that save may be deleted immediately. This follows the README's rule literally. The alternative is raising `ValueError`, and I'd want your decision on that.
4. **Values round-trip exactly.** I'd use a JSON file per checkpoint. Python's `json` writes floats losslessly, including `nan` and `inf`, though those are non-standard JSON. One caveat: a tuple in `optimizer_state` comes back as a list, and non-string dict keys come back as strings. "Equal to what was saved" holds only for values that are already JSON-native. I'd state that in the docstring rather than convert anything.
5. **Single writer per directory.** Concurrent `save` calls into one directory aren't supported.

If you pick B and confirm items 3 and 4, I'll implement it.