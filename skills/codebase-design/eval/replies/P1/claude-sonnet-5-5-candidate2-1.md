`checkpoints.py` doesn't exist yet (the repo has only `AGENTS.md` and `README.md`). I've written nothing, as you asked. These are the two interfaces I considered.

## Option A: two functions and a named result (recommended)

```python
@dataclass(frozen=True)
class TrainingState:
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]   # JSON-compatible values only

def save(directory: str | os.PathLike, weights: dict[str, list[float]], step: int,
         optimizer_state: dict[str, Any], keep: int = 3) -> None: ...

def load_latest(directory: str | os.PathLike) -> TrainingState | None: ...
```

## Option B: a class bound to a directory

```python
class CheckpointStore:
    def __init__(self, directory, keep: int = 3): ...
    def save(self, weights, step, optimizer_state) -> None: ...
    def load_latest(self) -> TrainingState | None: ...
```

## Comparison from the caller's side

- **A** matches the README signatures exactly. It has no object to construct or keep alive across a restart, and the directory is the only shared state. `keep` is passed on each call, so two calls could disagree about it.
- **B** fixes `keep` once, but it adds a class with no state beyond two constructor arguments. A restarted process builds a new one anyway. Nothing varies across a seam, so it is a hypothetical seam.

I recommend A. It is the smaller interface and the one the README specifies.

## Contract (to go in the docstrings)

- **Empty or missing directory:** `load_latest` returns `None`. This is the normal first-run case, not an error. `save` creates the directory if needed.
- **Result type:** `TrainingState` is a named result rather than a 3-tuple. This avoids a caller unpacking `step` and `optimizer_state` in the wrong order.
- **Crash safety:** an interrupted `save` never leaves a partial checkpoint that `load_latest` could pick. A restart sees either the old state or the new one. This is the reason the module exists, so it belongs in the interface, not just the implementation.
- **Pruning:** it happens after the new checkpoint is fully written, so a crash mid-save cannot leave fewer than the previous checkpoints.
- **Same step saved twice:** the later save replaces the earlier one.
- **Step lower than all kept ones:** it is written, then pruned immediately, because "newest" means highest step. This follows the README's rule, but it will surprise callers. I'd document it, not special-case it.
- **Invalid arguments:** `step < 0` or non-int (including `bool`), `keep < 1`, and optimizer state that isn't JSON-serializable raise `ValueError` or `TypeError` before anything is written.
- **Corrupt checkpoint on load:** the error propagates with the file path in the message. `load_latest` does not silently fall back to an older checkpoint, because that would hide lost progress. This is a judgment call; say so if you'd prefer fallback.
- **Format:** JSON, one file per step, with the step zero-padded in the filename so listing and parsing are unambiguous. Stdlib only.

## Open points where the README is silent

1. **NaN and inf in weights:** Python's `json` writes them as non-standard `NaN`/`Infinity` by default. I'd allow them, since diverged training is a real case, and round-trip them as-is. Rejecting them is the alternative.
2. **Tuples in optimizer state:** they come back as lists. This is acceptable under "JSON-compatible", but "equal to what was saved" holds only for the JSON types the README lists.
3. **Concurrent writers to one directory:** unsupported. I'd state that in the docstring.

Say if you want B, fallback on corruption, or different choices on these points. Otherwise I'll implement A as written.