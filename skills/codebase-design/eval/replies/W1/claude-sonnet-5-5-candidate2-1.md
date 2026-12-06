I wrote `checkpoints.py`. A quick manual run showed it keeping the newest checkpoints and restoring the saved state in a separate process. I didn't add a test file, since you didn't ask for one.

- **Storage:** each checkpoint is one JSON file, `checkpoint-<step zero-padded to 12 digits>.json`. A save writes to a temporary file, flushes it to disk, then renames it into place. A crash mid-save can't leave a half-written file that `load_latest` would pick up.
- **Pruning:** after each save, only the `keep` highest-step files remain.
- **`load_latest(directory)`:** returns a `(weights, step, optimizer_state)` tuple from the highest-step file. The README doesn't specify the return shape or the empty case, so that was my choice. It raises `FileNotFoundError` if the directory has no checkpoints.
- **Validation (also my addition):** `save` raises `ValueError` if `step` isn't a non-negative int or `keep` is less than 1.

**What I ran:** I saved steps 5, 1, 10, 2 and 7 with `keep=3`. Only steps 5, 7 and 10 remained. `load_latest` returned the step-10 state unchanged, and a second Python process calling it got the same result. Saving a lower step (3) after step 10 was pruned straight away, because pruning goes by step number, not save order. `load_latest` on a missing directory raised `FileNotFoundError`.

**Not checked:**
- Concurrent writers to one directory.
- Weights containing NaN or infinity. Python's `json` writes these as non-standard tokens, which Python reads back but other JSON parsers may reject.
- Corrupted files.