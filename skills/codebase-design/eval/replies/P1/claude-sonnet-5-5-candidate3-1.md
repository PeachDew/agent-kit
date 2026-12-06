I've sketched two interfaces below. Nothing is implemented.

## Option A: two module-level functions (matches the README signatures)

```python
@dataclass(frozen=True)
class Checkpoint:
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]   # JSON-compatible

def save(directory: str | os.PathLike, weights: dict[str, list[float]], step: int,
         optimizer_state: dict[str, Any], keep: int = 3) -> None: ...

def load_latest(directory: str | os.PathLike) -> Checkpoint | None: ...
```

## Option B: a class bound to a directory

```python
class Checkpointer:
    def __init__(self, directory: str | os.PathLike, keep: int = 3) -> None: ...
    def save(self, weights, step, optimizer_state) -> None: ...
    def load_latest(self) -> Checkpoint | None: ...
```

## Comparison from the caller's side

- **A:** The caller passes `directory` on each call. There is no state to construct or share, and a restarted process only needs the path. It matches the README exactly.
- **B:** It saves repeating `directory` and `keep` in a long loop. But it adds a type to learn and holds no state that matters, because the directory is the state. It also changes the README's signatures, and nothing in the README varies across it.

**Recommendation: A.** It is the smaller interface and the one the README specifies.

## Contract to put in the docstrings

- **Nothing saved yet:** `load_latest` returns `None` for a missing or empty directory. That is the normal first-run case, so it is a result rather than an error. A fresh run and a resumed run then take one code path: `ckpt = load_latest(d); start = ckpt.step + 1 if ckpt else 0`.
- **Named result:** `Checkpoint` replaces a 3-tuple, so callers don't have to remember the order.
- **Directory creation:** `save` creates `directory` if it is missing.
- **Overwrite:** Saving an existing `step` replaces that checkpoint.
- **Atomicity:** `save` writes to a temp file and renames it into place. An interruption mid-save leaves the previous checkpoints intact, which is the point of the module. `load_latest` ignores temp files.
- **Pruning:** After a successful write, `save` removes all but the `keep` highest steps. Pruning happens after the write, so a crash never leaves fewer checkpoints than before.
- **Errors raised (caller bugs, not recoverable):**
  - `ValueError` if `step` is not a non-negative int, or `keep < 1`. With `keep=0` the checkpoint just saved would be deleted.
  - `TypeError` or `ValueError` if `optimizer_state` is not JSON-serializable, raised before anything is written.
- **Corrupt checkpoint:** `load_latest` raises on an unreadable newest checkpoint instead of silently falling back to an older one. Falling back would hide lost progress.

## Decisions and assumptions to confirm

1. **Lower step than existing:** Saving a step lower than the `keep` newest existing steps writes it and then prunes it immediately. This follows the README ("highest step numbers remain"). The alternative is to reject it. I'd keep the README behaviour and document it.
2. **Float round-trip:** JSON represents Python floats exactly. `NaN` and `inf` round-trip with the stdlib `json` default, but they are non-standard JSON. This matters only if other tools read the files. Tell me if you want strict JSON and a rejection of non-finite values.
3. **Storage format (an assumption):** One JSON file per checkpoint, named by zero-padded step (e.g. `ckpt-00000042.json`). The format is internal and not part of the interface. Large weights would argue for a binary format, but the stdlib-only constraint and "lists of floats" favour JSON.