I wrote `checkpoints.py` with `save` and `load_latest` as the README describes, and checked it with a quick script rather than a test file.

- **Storage:** Each checkpoint is one JSON file named `checkpoint-<step zero-padded>.json`. A new process reads the same files, so state survives restarts.
- **Pruning:** `save` removes all but the `keep` highest-step checkpoints after each write. I saved steps 5, 1, 10, 2, 7 with `keep=3`, and only 5, 7 and 10 remained.
- **Loading:** `load_latest` returns `(weights, step, optimizer_state)` for the highest step. A fresh Python process returned the step-10 state exactly as saved.
- **Interrupted saves:** `save` writes to a temp file and renames it into place. A crash mid-save therefore can't leave a partial file that `load_latest` would pick up.
- **Errors:** `save` raises `ValueError` for a negative or non-int `step`, or for `keep < 1`. `load_latest` raises `FileNotFoundError` when the directory has no checkpoints.
- **Overwrite:** Saving the same step twice overwrites the earlier file.

I did not test non-finite floats, a corrupt checkpoint file, or concurrent writers.