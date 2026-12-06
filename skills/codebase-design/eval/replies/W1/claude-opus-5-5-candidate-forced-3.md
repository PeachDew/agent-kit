I've implemented `checkpoints.py` with the interface from the README: `save(directory, weights, step, optimizer_state, keep=3)` and `load_latest(directory)`. It uses only the standard library.

**Design choices:**
- **Return value:** `load_latest` returns a `Checkpoint` object with `weights`, `step` and `optimizer_state` fields, not a tuple whose order you'd have to remember.
- **Nothing saved yet:** if the directory is missing or holds no checkpoints, `load_latest` returns `None` instead of raising an error. A training script can then check for `None` and start fresh, with no special startup path. The README doesn't say what should happen here, so this is my own choice.
- **Safe if interrupted:** each checkpoint is one JSON file, `step-<n>.json`. It's written to a temporary file and only renamed into place once fully on disk. If a run is killed mid-save, the older checkpoints are untouched and `load_latest` never sees a half-written file.
- **Pruning:** after each save, only the `keep` highest steps remain. Other files in the directory are left alone, and saving the same step twice overwrites it.
- **Bad input:** a negative or non-int `step`, or `keep` below 1, raises `ValueError`. State that can't be stored as JSON raises `TypeError` before anything is written to disk.

**Checked in this session:** I ran a one-off script, not a committed test, covering:
- saving steps out of order (5, 1, 10, 3, 7) with `keep=3` left only steps 5, 7 and 10;
- a negative step and a non-JSON weight were both rejected without leaving files behind;
- a second Python process called `load_latest` and got step 10's weights and optimizer state back exactly.

**Not checked:**
- I didn't actually kill a process mid-save to test the interruption case.
- A temporary file left behind by a hard kill (`.tmp-*.part`) stays in the directory; it is ignored but never cleaned up.

I didn't add a test file, since the README doesn't ask for one. Nothing is committed.