I wrote `checkpoints.py`, and a quick check run against it passed.

The check saved steps 5, 1, 10, 7 and 2 with the default `keep=3`. Only steps 5, 7 and 10 remained, and `load_latest` returned step 10 with identical weights and optimizer state. A second, separate process then loaded step 10 from the same directory. I did not add a test file.

The interface is two functions:
- **`save(directory, weights, step, optimizer_state, keep=3)`**
  - Writes one JSON file per step, named `ckpt-<12-digit step>.json`, then deletes all but the `keep` highest steps.
  - The write goes to a temporary file and is then renamed into place, so a crash mid-save leaves the earlier checkpoints intact. Half-written files are never picked up by `load_latest`.
  - It creates the directory if missing. Saving a step that already exists replaces it.
  - It raises `ValueError` if `step` is not a non-negative int or `keep` is below 1.
- **`load_latest(directory)`** returns a `Checkpoint` named tuple with `weights`, `step` and `optimizer_state`.

Two choices go beyond the README:
- `load_latest` returns `None` when the directory is missing or has no checkpoints, so a fresh run starts without special-case error handling. Say if you would rather it raise.
- A crash during a save can leave a `.tmp-*` file behind. I did not add cleanup for it.