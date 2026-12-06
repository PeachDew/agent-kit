## Proposed interface for `checkpoints.py`

Below are two candidate designs, a comparison of how each looks from the calling code, and the one I recommend.

### Option A: module functions that return a named type (recommended)

```python
class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]

def save(directory: str | os.PathLike, weights: dict[str, list[float]], step: int,
         optimizer_state: dict[str, Any], keep: int = 3) -> None:
    """Write the state for `step` under `directory`, creating the directory if needed.
    The write is atomic, so a crash leaves either the old set of checkpoints or the
    new one, never a partial file. Saving a step that already exists replaces it.
    Afterwards only the `keep` highest steps remain.
    Raises ValueError if step < 0 or keep < 1, and TypeError if optimizer_state is
    not JSON-serialisable."""

def load_latest(directory: str | os.PathLike) -> Checkpoint | None:
    """Return the checkpoint with the highest step, equal to what was saved.
    Return None if `directory` is missing or holds no checkpoints.
    Raise if the newest checkpoint is unreadable, without falling back to an older one."""
```

### Option B: a class that holds the directory and the `keep` setting

```python
class CheckpointStore:
    def __init__(self, directory, keep: int = 3): ...
    def save(self, weights, step, optimizer_state) -> None: ...
    def load_latest(self) -> Checkpoint | None: ...
```

### Comparison from the calling code

- **Option A matches the README.** The README names `save(directory, weights, step, optimizer_state, keep=3)` and `load_latest(directory)` as module-level calls. Option B would change both signatures, so it conflicts with the spec.
- **Option B's main benefit is small here.** It saves repeating `directory` and `keep` at each call site. A training loop usually has one save site and one load site, so there is little repetition to remove.
- **Both are equally easy to test.** Each takes the directory as a parameter, so a test can pass a temporary directory and a second process can load from it.

**Recommendation: Option A.** It is the interface the README specifies, and the class in Option B adds nothing at two call sites.

### Decisions inside Option A

- **`Checkpoint` is a `NamedTuple`, not a plain tuple.** Callers can unpack it in the README's order (`weights, step, opt = ...`) or read `.step` by name.
- **`load_latest` returns `None` when nothing has been saved.** A fresh run is a normal case, not an error, so a resume reads `ckpt = load_latest(d); start = ckpt.step + 1 if ckpt else 0`.
- **An unreadable newest checkpoint raises an error.** If `load_latest` silently fell back to an older checkpoint, the run would lose training progress without anyone noticing. Atomic writes should make this case rare.
- **Storage format (implementation detail, not part of the interface):** one JSON file per step, with the step number in the filename so pruning can work from the directory listing alone. Python's `json` module round-trips floats exactly, so "equal to what was saved" holds. NaN and infinity are written in a non-standard form (`NaN`, `Infinity`), but Python's `json` reads them back.

### Assumptions that would change the plan if wrong

1. **Pruning is by step number, not by when a checkpoint was saved.** The README says "the highest step numbers". So if a run saves step 5 while steps 10, 20 and 30 exist (with `keep=3`), step 5 is deleted as soon as it is written. A run restarted from an older checkpoint without clearing the directory would lose its new saves until it passes step 10. I am following the README as written. If "newest" should mean most recently written, the pruning rule changes.
2. **Only one process writes to a directory at a time.** I don't plan any locking, so two runs saving to the same directory could prune each other's checkpoints.
3. **Every file in the directory that matches the checkpoint naming pattern belongs to this module.** Pruning ignores other files.