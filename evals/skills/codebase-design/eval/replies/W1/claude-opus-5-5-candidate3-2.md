I added `checkpoints.py`, which covers every point in the README. I ran one scripted check, not a test file: I saved steps 5, 1, 10, 3 and 7 in that order with `keep=3`, and only steps 5, 7 and 10 were left. A separate Python process then called `load_latest` and got step 10 back with weights and optimizer state exactly equal to what was saved, including `1e-300` and `inf`. I did not test crashing in the middle of a save.

How it works:
- **Storage:** each checkpoint is one JSON file, `ckpt-<step>.json`. A save writes to a temporary file, flushes it to disk, then renames it into place. If a run is killed mid-save, the newest complete checkpoint is still there and `load_latest` never reads a half-written file.
- **Return value:** `load_latest` returns a named tuple, `Checkpoint(weights, step, optimizer_state)`.

Decisions the README left open:
- **Nothing saved yet:** `load_latest` returns `None`, including when the directory doesn't exist. A first run can then start from scratch without catching an exception.
- **Same step saved twice:** the second save replaces the first.
- **Bad arguments:** `save` raises `ValueError` if `step` is not a non-negative int or `keep` is less than 1.

One limit comes from using JSON: dict keys inside the optimizer state always come back as strings, so `{1: ...}` loads as `{"1": ...}`. The README's "JSON-compatible values" arguably already excludes integer keys, but it may matter if your optimizer state is keyed by parameter index.