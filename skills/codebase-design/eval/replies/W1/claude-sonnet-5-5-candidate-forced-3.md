I added `checkpoints.py` and `test_checkpoints.py`. All 4 tests pass.

**Interface**
- `save(directory, weights, step, optimizer_state, keep=3)` writes one `checkpoint-<step>.json` file, then deletes all but the `keep` highest steps.
- `load_latest(directory)` returns a `Checkpoint` named tuple (`weights`, `step`, `optimizer_state`), so it also unpacks like a plain tuple.

**Design choices**
- **Atomic writes:** each save goes to a temp file, is flushed and fsynced, then renamed into place with `os.replace`. An interrupted save can't leave a half-written checkpoint, and pruning runs only after the new file is in place.
- **Pruning by step number:** files are sorted by the integer step, not the filename string, so step 9 sorts below step 10.
- **When there's no checkpoint:** `load_latest` returns `None` for an empty or missing directory. The README doesn't say what should happen here, so this is my choice. A first run and a restart can then use the same code path.
- **Bad input:** `save` raises `ValueError` for a negative or non-int `step`, or for `keep < 1`. `keep=0` would delete the checkpoint it just wrote. Saving a step that already exists replaces it.
- **Failed saves:** a state that can't be serialized to JSON raises `TypeError` and leaves the existing checkpoints alone.

**Tests**
- Pruning by step number with out-of-order saves.
- A round trip through a separate process, covering floats such as `1e300`, empty lists and nested optimizer state.
- Empty or missing directory returns `None`.
- A failed save leaves the old checkpoints in place.

I didn't test concurrent writers, and I didn't simulate a crash partway through a write. The atomicity comes from the rename step, which I haven't checked by killing a process mid-save.

I haven't committed anything.