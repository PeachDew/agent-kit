I added `checkpoints.py` with `save` and `load_latest`, using only the standard library.

**How it works:**
- Each checkpoint is one JSON file, `checkpoint-<step>.json`. Python's JSON writes floats so they read back to exactly the same value.
- `save` writes to a temporary file first, forces it to disk, then renames it into place in one step. If the run is interrupted mid-save, `load_latest` won't find a half-written checkpoint. Saving a step that already has a checkpoint replaces it.
- After each save, it keeps the `keep` checkpoints with the highest step numbers and deletes the rest. Files that don't match the naming pattern are never touched.

**Decisions the README left open:**
- `load_latest` returns a tuple, `(weights, step, optimizer_state)`.
- `load_latest` raises `FileNotFoundError` when the directory has no checkpoints or doesn't exist.
- `save` raises `ValueError` if `step` is not a non-negative int or `keep` is less than 1.

**One consequence to know about:** because "newest" means highest step, saving a step lower than all the kept ones deletes that checkpoint straight away. In my test, steps 1, 2, 10, 5, 20 with `keep=3` left 5, 10 and 20.

**Tested:** I ran that save sequence in one process. A second process then called `load_latest` and got back step 20 with identical weights (including `1e-300`) and the same nested optimizer state. A missing directory raised `FileNotFoundError`. I didn't test an actual interruption mid-save or two processes writing to the same directory at once, and I didn't add a test file to the repo.