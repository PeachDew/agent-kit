I wrote `checkpoints.py`, using only the standard library. I checked it with a two-process smoke test. The first process saved steps 5, 1, 10, 3 and 7 out of order with `keep=3`, and only steps 5, 7 and 10 were left in the directory. A second process then called `load_latest` and got back exactly the weights, step and optimizer state saved for step 10. I didn't add a test file.

**How it works:**
- **Storage:** each checkpoint is one JSON file, `ckpt-<step, 12 digits>.json`. JSON stores floats in a form that reads back as the same value.
- **Safe saves:** a save writes to a temporary file, forces it to disk, then renames it into place. If a run is killed partway through a save, `load_latest` can't pick up a half-written checkpoint. A temp file left behind by a killed save is ignored but not cleaned up.
- **Pruning:** after each save, everything except the `keep` highest step numbers is deleted.

**Choices the README didn't specify:**
- `load_latest` returns a tuple `(weights, step, optimizer_state)`, and raises `FileNotFoundError` if the directory has no checkpoints.
- `save` raises `ValueError` if `step` is not a non-negative int or `keep` is less than 1.
- Saving the same step twice replaces the earlier checkpoint.
- Because pruning goes by step number, not save time, a save for a lower step than the `keep` already on disk is deleted straight away. In the test, step 1 disappeared as soon as it was saved. That follows the README's "highest step numbers" rule, but it could surprise someone who rewinds a run and saves again.