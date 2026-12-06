Two candidate interfaces, then my recommendation and the contract details that apply to whichever one you choose.

## Option A: module functions (the README's shape)

```python
class Checkpoint(NamedTuple):
    weights: dict[str, list[float]]
    step: int
    optimizer_state: dict[str, Any]

def save(directory: str | os.PathLike, weights: dict[str, list[float]], step: int,
         optimizer_state: dict[str, Any], keep: int = 3) -> None:
    """Persist the state for `step`, then delete all but the `keep` highest-step checkpoints."""

def load_latest(directory: str | os.PathLike) -> Checkpoint | None:
    """Return the highest-step checkpoint, or None if the directory has none (or doesn't exist)."""
```

## Option B: a handle object

```python
class CheckpointStore:
    def __init__(self, directory: str | os.PathLike, keep: int = 3): ...
    def save(self, weights, step, optimizer_state) -> None: ...
    def load_latest(self) -> Checkpoint | None: ...
```

## Comparison from the caller's side

- **A** matches the README exactly. Each call is self-contained, and a restarted process needs no setup before `load_latest(dir)`. The cost is that the caller passes `directory` and `keep` on every save. If `keep` changes between calls, retention changes with it, and that is harmless.
- **B** fixes `directory` and `keep` once, which is tidier inside a training loop. However, the README specifies `save(directory, ...)` and `load_latest(directory)` as module-level functions, so B departs from the spec. It also adds a type the caller has to construct. With only one storage backend in sight, that type gives no extra leverage.

**I recommend A.** It is what the spec asks for, and B's one advantage is saving a single argument per call.

## Contract details (apply to either option)

1. **`Checkpoint` is a `NamedTuple`, not a plain tuple or dict.** Callers can write `ckpt.step`, and `weights, step, opt = load_latest(d)` also works. *Assumption:* the README's "returns the weights, the step and the optimizer state" doesn't specify the shape, and a NamedTuple satisfies both readings.
2. **Empty directory returns `None` rather than raising.** "Nothing saved yet" is the normal first-run case, so callers write `if (ckpt := load_latest(d)) is None: start fresh`. *This is my choice. The README is silent on it.*
3. **Saves are atomic.** Each checkpoint is written to a temp file, flushed, then moved into place with `os.replace`. Older checkpoints are pruned only after that move. If the process dies mid-save, `load_latest` returns the previous good checkpoint, never a half-written one. This is a guarantee callers can rely on, so it belongs in the docstring.
4. **Saving a step that already exists overwrites it.** A run that resumes and re-saves the same step should not fail.
5. **Saving a step lower than the current newest is allowed, but it may be pruned immediately.** For example, with `keep=3` and existing steps 10, 20, 30, saving step 5 leaves 10, 20, 30. That follows from "keep the highest steps", but it could surprise someone. **Open question:** should this raise instead?
6. **Only the module's own files are touched.** It recognises its checkpoint files by a fixed name pattern (e.g. `ckpt-{step:012d}.json`), ignores other files in the directory, and never deletes them.
7. **`save` creates `directory` if it is missing.**
8. **Errors:**
   - `ValueError` if `step` is not a non-negative `int` or `keep < 1`.
   - `TypeError` (from `json`) if `optimizer_state` or `weights` isn't JSON-serialisable.
   - `OSError` from the filesystem propagates unchanged.
   - A corrupt checkpoint file found by `load_latest` raises with the file's path. It is not skipped silently. **Open question:** should it fall back to the next-newest checkpoint instead?
9. **One writer per directory.** Concurrent `save` calls on the same directory are not supported.

**Format:** one JSON file per checkpoint, using only the standard library. Python's `json` round-trips floats exactly, so the loaded state equals what was saved, which satisfies the README's "equal to what was saved".

I haven't written any code or files. Items 5 and 8 are the decisions I'd like you to confirm before I implement.