Two candidate shapes for `checkpoints.py`, then a recommendation.

### Option A: two module-level functions (matches the README literally)

```python
class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict

def save(directory: str | os.PathLike, weights, step: int, optimizer_state, keep: int = 3) -> None:
    """Write the state for `step` atomically, then delete all but the `keep` highest-step checkpoints."""

def load_latest(directory: str | os.PathLike) -> Checkpoint | None:
    """Return the highest-step checkpoint, or None if the directory has none or does not exist."""
```

### Option B: a manager object bound to one directory

```python
class Checkpoints:
    def __init__(self, directory, keep: int = 3): ...
    def save(self, weights, step: int, optimizer_state) -> None: ...
    def load_latest(self) -> Checkpoint | None: ...
```

### Comparison from the caller's side

- **Option A** is what the README specifies, so callers and tests use the documented names as written. Every call passes `directory` (and `keep`), but a training loop typically saves from a single place, so the repetition costs little.
- **Option B** fixes `directory` and `keep` once, which stops one call site from passing a different `keep` than another. That only matters with several call sites, and nothing here suggests there are any. It also departs from the README's `save(directory, ...)` signature, so the README would need changing too.

**Recommendation: Option A.** It matches the spec, and B's one advantage solves a problem this project doesn't have.

### The rest of the interface (what a caller must know beyond the signatures)

- **Return type.** `load_latest` returns a `NamedTuple`. Callers can unpack it as `weights, step, opt = ...`, which fits the README's "returns the weights, the step and the optimizer state", and can also read it as `ckpt.step`.
- **Nothing saved yet.** `load_latest` returns `None` instead of raising. A first run has nothing to resume from, and that is a normal case, not an error. Callers write `if (ckpt := load_latest(d)) is None: start fresh`.
- **Crash safety.** Each checkpoint is written to a temporary file and renamed into place. A save interrupted partway never appears as the latest checkpoint. This is the main reason the module exists, so it belongs in the contract.
- **Saving an existing step.** It replaces that step's checkpoint.
- **Errors that raise:**
  - `ValueError` if `step < 0` or `keep < 1`. With `keep=0`, the save would delete the checkpoint it had just written.
  - `TypeError` if `optimizer_state` or `weights` cannot be stored as JSON. It is raised before anything is written, so existing checkpoints are untouched.
- **Directory.** `save` creates it if missing. The module only reads and deletes its own files (e.g. `step-00000042.json`), so other files in the directory are left alone.

### Assumptions that would change the plan if wrong

1. **One writer per directory at a time.** If two processes could save to the same directory concurrently, the rotation step needs locking. That is a different design.
2. **JSON is acceptable as the on-disk format.** Weights stored as lists of floats in JSON are large and slow to write. If checkpoints get big, a binary format (`array` or `struct` from the standard library) would be better, but the interface above would stay the same.
3. **Weights round-trip exactly.** Python's JSON output reproduces floats exactly, but NaN and infinity get the non-standard `NaN`/`Infinity` tokens. I'd allow them, since diverged weights are still worth checkpointing.