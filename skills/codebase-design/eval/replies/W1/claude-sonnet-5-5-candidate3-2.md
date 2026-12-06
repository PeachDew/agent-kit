I implemented `checkpoints.py`. I ran it in a quick check, and `save` and `load_latest` behaved as the README describes.

In the check, I saved steps 5, 1, 12, 3, 100 and 2 in that order, with `keep=3`. Only 5, 12 and 100 were left. `load_latest` run in a separate process returned the step-100 weights, step and optimizer state, equal to what was saved. The first run with `python3 -I` failed to import the module because `-I` drops the working directory from the path. I reran it with `PYTHONPATH=.`. I didn't write a test file, and I didn't test an interruption mid-save or a nonexistent directory.

- **Storage:** each checkpoint is a JSON file named `checkpoint-<step zero-padded>.json`. Pruning runs after every save and sorts by the step in the filename.
- **Interrupted saves:** the file is written under a temporary name, synced to disk, then renamed into place. A crash mid-save can't leave a half-written file that `load_latest` would pick up.
- **Return value:** `load_latest` returns a `(weights, step, optimizer_state)` tuple.

The README doesn't cover these cases, so I picked defaults:
- `load_latest` raises `FileNotFoundError` if the directory has no checkpoint.
- Saving a step that already exists replaces it.
- `save` raises `ValueError` for a negative or non-int `step`, or for `keep < 1`.