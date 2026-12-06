I've written `checkpoints.py`. I tested it with a throwaway script and didn't add any test files.

**What the test showed:**
- I saved steps 5, 1, 12, 3, 9, 20 and 100 out of order with `keep=3`. Only steps 12, 20 and 100 were left.
- A second Python process called `load_latest` on the same directory and got step 100 back. The weights matched exactly, including `1/3` and `1e-300`, and so did the nested optimizer state.
- Calling `load_latest` on a directory with no checkpoints raised `FileNotFoundError`.

**How it works:** each checkpoint is one JSON file, `ckpt-<step>.json`. A save writes to a temporary file, flushes it to disk and then renames it into place in one step. If a run is killed mid-save, it never leaves a half-written checkpoint for `load_latest` to read. Old checkpoints are deleted only after the new one is safely saved.

**Choices the README didn't settle:**
- `load_latest` returns a tuple `(weights, step, optimizer_state)`.
- If there are no checkpoints, `load_latest` raises `FileNotFoundError` rather than returning `None`.
- `save` raises `ValueError` if `step` is not a non-negative int or `keep` is less than 1.
- Saving a step number that already exists replaces that checkpoint.
- Values are saved as JSON, so tuples come back as lists and non-string dict keys come back as strings. Anything that fits the README's "JSON-compatible" description comes back unchanged.

**Not tested:**
- An actual crash in the middle of a save.
- Two processes writing to the same directory at once. There is no locking, so this is not supported.