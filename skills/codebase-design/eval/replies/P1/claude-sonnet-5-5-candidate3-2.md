I haven't written any code. `README.md` is the only file in the repo, so this proposal comes from it alone.

## Option A: module-level functions (matches the README signatures)

```python
@dataclass(frozen=True)
class Checkpoint:
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]

def save(directory: str | os.PathLike, weights: dict[str, list[float]],
         step: int, optimizer_state: dict[str, Any], keep: int = 3) -> None
def load_latest(directory: str | os.PathLike) -> Checkpoint | None
```

- `save` writes the checkpoint for `step`, then deletes all but the `keep` highest-step checkpoints. It creates `directory` if it is missing.
- Saving a step that already exists replaces it.
- `save` raises `ValueError` for a negative or non-int `step`, or for `keep < 1`. It also raises for weights or optimizer state that can't be serialized. It raises before touching the directory, so bad input never leaves a partial checkpoint.
- `load_latest` returns the checkpoint with the highest step, or `None` if the directory is missing or holds no checkpoint. A first run has nothing to resume, so this is a normal result, not an error.

## Option B: a store object

```python
class CheckpointStore:
    def __init__(self, directory, keep: int = 3) -> None
    def save(self, weights, step, optimizer_state) -> None
    def load_latest(self) -> Checkpoint | None
```

The contracts are the same as in A. `directory` and `keep` are fixed once at construction.

## Comparison from the caller's side

| | A | B |
|---|---|---|
| Matches README signatures | yes | no |
| Repeating `directory`/`keep` per call | yes | no |
| State held between calls | none, so a new process behaves like the old one | none that matters, but it looks stateful |
| Surface to learn | 2 functions, 1 type | 1 class, 2 methods, 1 type |

B only helps if callers pass the same `directory` and `keep` on every call. Nothing in the README suggests anything varies across that seam, so B adds a hypothetical abstraction. **I recommend A.** It matches the stated signatures, and nothing carries over between calls, which fits the requirement that checkpoints outlive the process.

## Design decisions that are mine, not the README's

- **`load_latest` returns `Checkpoint | None`.** The README doesn't say what happens on an empty directory. I chose `None` over raising `FileNotFoundError`, so the first-run case is one `if`. Say if you want it to raise instead.
- **A named `Checkpoint` instead of a 3-tuple.** Positional unpacking of `(weights, step, optimizer_state)` is easy to get in the wrong order.
- **Interruption safety is part of the contract, not an extra.** A crash mid-`save` must never leave a file that `load_latest` picks up as the newest. Implementation intent: write to a temporary file and rename it into place, and prune only after the rename. A half-written file is then never visible, and a crash before pruning leaves extra old checkpoints, not too few.
- **Corrupt or foreign files in `directory` are not silently skipped.** Skipping them could resume from an older step without anyone noticing. Files that don't match the checkpoint naming pattern are ignored. A file that matches the pattern but fails to parse raises a clear error.
- **Storage format is internal.** I'd use one JSON file per step, named with a zero-padded step number. Python floats round-trip exactly through JSON's `repr`. This is not in the interface.

## Assumptions that would change the plan if wrong

- A single writer per directory. Concurrent saves from several processes would need locking, and I'm not proposing that.
- Weights and optimizer state stay JSON-compatible. `NaN` and `inf` are accepted by Python's `json` module but aren't standard JSON. I'd allow them, since diverged training can produce them, but it's your call.
- "Equal to what was saved" means `==` on the loaded values. Tuples, for instance, would come back as lists.

Reply with A or B, and with any changes to the `None` and `NaN` choices, and I'll implement it.