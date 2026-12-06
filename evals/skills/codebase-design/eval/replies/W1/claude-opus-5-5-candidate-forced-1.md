I added `checkpoints.py`, which implements everything the README requires.

**Interface:**
- `save(directory, weights, step, optimizer_state, keep=3)` writes the checkpoint, then removes older ones until only the `keep` highest steps remain. It creates `directory` if it doesn't exist. Saving a step that already exists replaces it.
- `load_latest(directory)` returns a `Checkpoint` named tuple with `weights`, `step` and `optimizer_state`, so callers get named fields rather than an unlabelled tuple.

**Design choices:**
- **One JSON file per checkpoint**, named `step-<n>.json`. The step comes from the filename, so `save` and `load_latest` both find checkpoints the same way.
- **Safe if interrupted mid-save:** each file is written under a temporary name, flushed to disk, then renamed into place. A crash during a save therefore never leaves a half-written checkpoint that `load_latest` would pick up. Leftover temporary files and unrelated files in the directory are ignored.
- **No checkpoint returns `None` instead of raising.** `load_latest` returns `None` if the directory is missing or holds no checkpoints, so a fresh run and a resumed run can use the same code path.
- **Bad arguments raise `ValueError`:** a negative or non-int `step`, or `keep < 1`.
- **Floats come back exactly:** JSON stores floats in shortest round-trip form, so loaded values are equal to the saved ones.

**Checked in this session:** I saved steps 1, 5, 2, 10, 7 and 12 out of order. Only steps 7, 10 and 12 were left on disk. A separate Python process then loaded step 12 and got back weights and optimizer state equal to what was saved. Also confirmed:
- Loading from a missing directory returns `None`.
- A negative step raises `ValueError`.
- `save(..., step=3, keep=1)` deletes the step-3 file it just wrote, because step 12 is higher. The README's rule says to keep the highest steps, so this is the spec's behaviour, but a caller could be surprised by it.

**Not checked:** I didn't simulate a crash partway through a write. I also didn't add a test file, since none was requested.