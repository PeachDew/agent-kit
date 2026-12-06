**Proposal: `checkpoints.py` public interface (not implemented)**

The README doesn't say what `load_latest` returns, what happens when nothing is saved, or what bad arguments do. The proposal fills those gaps, and I mark them as my decisions.

### Option A: two functions plus a named result type (recommended)

```python
@dataclass(frozen=True)
class Checkpoint:
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]

def save(directory: str | os.PathLike, weights: dict[str, list[float]],
         step: int, optimizer_state: dict[str, Any], keep: int = 3) -> None: ...

def load_latest(directory: str | os.PathLike) -> Checkpoint | None: ...
```

### Option B: a class bound to a directory

```python
class CheckpointStore:
    def __init__(self, directory: str | os.PathLike, keep: int = 3) -> None: ...
    def save(self, weights, step, optimizer_state) -> None: ...
    def load_latest(self) -> Checkpoint | None: ...
```

### Comparison from the caller's side

- **Fit to the README:** A matches the signatures the README gives. B changes them and adds a lifecycle (construct, then use) that holds no state. Every call would read from disk anyway, because a new process must get the state back.
- **Depth:** Both hide the same behaviour: file layout, atomic write, pruning, and finding the highest step. B adds an interface (a class and a constructor) without adding capability, so I would choose A.
- **Restart story:** In A the restarted run calls `load_latest(dir)` and passes the same `dir` to `save`. In B it rebuilds the store. They are equal in effort, and A has less to learn.
- **Return type:** Both use a named `Checkpoint` rather than a bare 3-tuple, because the three parts are easy to unpack in the wrong order.

### Contract decisions (shared by both options; these are mine, not from the README)

1. **Nothing saved yet:** `load_latest` returns `None`. This is the normal first-run case after a restart, so it is a defined result and not an exception. A missing directory also returns `None`.
2. **Directory creation:** `save` creates `directory` if it is missing.
3. **Same step saved twice:** the later save replaces the earlier one.
4. **Saving a step lower than the existing newest:** the pruning rule keeps the highest step numbers, so with `keep` newer checkpoints already present, the new save is removed immediately. The call still returns normally.
5. **Interrupted save:** a crash mid-save must never leave a partial checkpoint that `load_latest` picks up. Writes are atomic (temp file, then `os.replace`), and `load_latest` ignores stray temp files. The README implies this by saying runs get interrupted, but it doesn't state it.
6. **Invalid arguments raise `ValueError`:**
   - `step` that is not a non-negative `int` (`bool` rejected)
   - `keep < 1`, because `keep=0` would delete the checkpoint just saved
   - non-JSON-compatible `optimizer_state`
   Validation happens before anything is written.
7. **Corrupt checkpoint file:** `load_latest` raises and does not skip to an older one. Silently resuming from an older step would hide data loss. I'm least sure about this one, so it's the one to push back on.
8. **Round-trip equality:** state is stored as JSON. Floats round-trip exactly. Tuples come back as lists, and dict keys must be strings, so "equal to what was saved" holds only for the README's stated types. Files not matching this module's naming pattern in `directory` are left alone by pruning.

### Assumptions that would change the plan

- If weights can be large (millions of floats), JSON becomes slow and bulky. The format is internal, so it could switch to `array`/`struct` binary without touching the interface.
- If several processes may save to the same directory at once, I'd need locking, which this design doesn't have.

Please confirm Option A and decision 7, or tell me what to change, and I'll implement it.