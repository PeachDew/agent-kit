I wrote `checkpoints.py` with `save` and `load_latest` as the README describes.

I checked it with a quick script. I saved steps 1, 2, 10, 3 and 100 in that order, with the default `keep=3`. Only steps 3, 10 and 100 remained. A second Python process then loaded step 100 with the weights and optimizer state unchanged. I didn't write a test file.

Implementation details:
- **Storage:** each checkpoint is one JSON file named `checkpoint-<step>.json`.
- **Newest checkpoint:** "newest" means the highest step number, compared as integers. Step 10 therefore counts as newer than step 9.
- **Interrupted saves:** a save writes to a temporary file, syncs it to disk, then renames it into place. A crash mid-save can't leave a half-written checkpoint for `load_latest` to pick up.
- **Return value:** `load_latest` returns `(weights, step, optimizer_state)`.

Some behaviour the README doesn't specify, which I chose:
- `load_latest` raises `FileNotFoundError` when there are no checkpoints.
- `save` raises `ValueError` for a negative or non-int `step`, or for `keep < 1`.
- If you save a step lower than the `keep` newest, it is deleted straight away. That follows from the pruning rule.
- Saving the same step twice overwrites the earlier file.