Proposal below. Nothing is written or implemented.

**Option A: module-level functions, as the README specifies (recommended)**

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

**Option B: a store object**

```python
class CheckpointStore:
    def __init__(self, directory, keep: int = 3): ...
    def save(self, weights, step, optimizer_state) -> None: ...
    def load_latest(self) -> Checkpoint | None: ...
```

**Comparison from the caller's side**
- A matches the README signatures exactly. Each call is self-contained, and there is no state to keep between a run and its restart.
- B saves repeating `directory` and `keep`. But `keep` is fixed for the object's lifetime, and nothing in the README needs that state. It adds a class and constructor to learn for no behavior A lacks.
- Under B, `directory` and `keep` would be validated at construction rather than per call. That is the only real gain, and it is small.

I recommend A. The README names plain functions, and B has no second use that would justify a seam.

**Interface contracts (A)**
- **Return type:** `load_latest` returns a named `Checkpoint` instead of a bare 3-tuple, so callers don't have to remember the order of weights, step and optimizer state.
- **Empty directory:** `load_latest` returns `None` when the directory is missing or holds no checkpoints. A first run is a normal case, so it doesn't raise. The caller writes `ckpt = load_latest(d) or fresh_state()`.
- **Corrupt checkpoint:** a corrupt or unreadable checkpoint raises. It is not skipped silently, because falling back to an older save would hide lost work.
- **Creating the directory:** `save` creates `directory` if it is missing.
- **Atomic writes:** `save` is atomic. It writes a temp file and then `os.replace`s it, so an interruption mid-save never leaves a half-written file as the newest checkpoint.
- **Same step:** saving the same `step` twice overwrites the earlier checkpoint.
- **Pruning:** pruning keeps the `keep` highest steps, compared numerically, so step 10 sorts above step 9. It only touches files that match the module's own filename pattern, never other files in `directory`.
- **Validation:** `ValueError` for a negative or non-int `step`, or for `keep < 1`. `keep=0` would delete the checkpoint just saved. A `weights` or `optimizer_state` that isn't JSON-serializable raises `TypeError` before any file is touched.
- **Storage:** storage is JSON, one file per step, with the step zero-padded in the filename. It is standard library only. Python's float `repr` round-trips exactly, so loaded weights equal saved ones.

**Assumptions and open questions**
1. The README doesn't say what happens when `save` is called with a step lower than the existing newest, for example after a rewind. Under "keep the newest" rules the new checkpoint could be pruned immediately. My default is to follow the rule literally and document it. Say so if you'd rather raise an error in that case.
2. I assumed `bool` is not a valid `step`, even though it is an `int` subclass.
3. I assumed `NaN` and `inf` weights are accepted (Python's `json` allows them by default) and round-trip as-is.
4. I assumed a single writer per directory. There is no cross-process locking.