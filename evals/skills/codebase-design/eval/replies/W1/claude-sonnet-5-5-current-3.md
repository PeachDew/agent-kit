I added `checkpoints.py` with `save` and `load_latest`, and a quick manual check passed. I didn't add a test file.

- **Storage:** each checkpoint is a JSON file named `checkpoint-<step zero-padded to 12 digits>.json`.
- **Atomic writes:** `save` writes to a temp file and renames it, so an interrupted save can't leave a half-written checkpoint for `load_latest` to find.
- **Pruning:** after each save, only the `keep` highest steps remain. Saving a step lower than the kept ones means that step is pruned straight away. Saving an existing step overwrites it.
- **Return value:** `load_latest` returns a tuple `(weights, step, optimizer_state)`. The README doesn't specify the shape, so that was my choice.
- **Errors:** `load_latest` raises `FileNotFoundError` if the directory is missing or has no checkpoints. `save` raises `ValueError` for a negative or non-int `step`, or for `keep < 1`.

**What I ran:** I saved steps 1, 5, 3, 10 and 2 with `keep=3`, and only steps 3, 5 and 10 were left. `load_latest` returned the step 10 state exactly as saved. A second, separate Python process loaded the same state from the same directory.

**What I didn't check:**
- Interrupting a save partway.
- Concurrent writers.
- `NaN` and `inf` weights. Python's `json` accepts them by default, but I didn't run them.