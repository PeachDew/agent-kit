I wrote `checkpoints.py` using only the standard library. I checked it with a short script, but I didn't add test files.

**What I ran:**
- I saved steps 5, 1, 10, 2 and 7 out of order with `keep=3`. Only 10, 7 and 5 were left in the directory.
- `load_latest` returned the step 10 weights, step and optimizer state, equal to what was saved.
- A separate Python process called `load_latest` on the same directory and got step 10 back.
- Calling `load_latest` on a directory with no checkpoints raised `FileNotFoundError`.

**How it works:**
- `save` writes `checkpoint-<step>.json` into `directory`, creating the directory if needed. It writes to a temporary file and renames it into place, so a crash mid-save can't leave a half-written checkpoint.
- Pruning sorts by step number, so out-of-order saves are handled and the newest steps are the ones kept.
- `load_latest` returns a `(weights, step, optimizer_state)` tuple.

**Choices the README doesn't specify:**
- **Validation:** `save` raises `ValueError` if `step` isn't a non-negative int or if `keep` is below 1.
- **Same step twice:** saving a step again overwrites the earlier file.

I didn't test the validation errors, the overwrite case or a crash mid-save.