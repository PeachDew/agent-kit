I implemented `checkpoints.py` using only the standard library, and a quick test run gave the behaviour the README asks for.

**How it works**
- Each checkpoint is one JSON file in the directory, named `ckpt-<step>.json` (the step is zero-padded).
- `save` writes the state to a temporary file, forces it to disk, then renames it into place. Because the rename is atomic, a run that's interrupted mid-save never leaves a half-written checkpoint that `load_latest` could pick up.
- After writing, `save` deletes everything except the `keep` checkpoints with the highest steps.
- `load_latest` returns `(weights, step, optimizer_state)` from the checkpoint with the highest step.

**What I checked**
- In one process I saved steps 5, 1, 20, 3, 10 and 100 with `keep=3`. Only 10, 20 and 100 were left on disk.
- A second, separate process loaded step 100. The weights and optimizer state came back identical, including floats like `1/3` and `-2e-300`.
- Loading from a directory with no checkpoints raises an error.

I didn't test a real crash in the middle of a save. The protection there comes from how the write is done, not from a test.

**Choices the README didn't cover**
- `load_latest` raises `FileNotFoundError` when there are no checkpoints.
- `save` creates the directory if it doesn't exist.
- Saving a step that already has a checkpoint replaces it.
- `save` raises `ValueError` if `step` is negative or not an int, or if `keep` is less than 1.
- Saving a step lower than the `keep` newest ones writes the file and then deletes it straight away. That follows the rule that only the highest steps remain.

I haven't committed anything.