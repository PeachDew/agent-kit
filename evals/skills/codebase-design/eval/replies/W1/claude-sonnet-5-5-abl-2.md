I wrote `checkpoints.py` with `save` and `load_latest` as the README describes. I checked it with one manual run in a temporary directory, not a test suite.

In that run I saved steps 1, 2, 10, 3 and 9 with `keep=3`. Only steps 10, 9 and 3 remained, so ordering is numeric and out-of-order saves are pruned correctly. `load_latest` run in a separate Python process returned step 10 with weights and optimizer state equal to what was saved, so state survives across processes. I didn't test an interruption mid-write.

- **Storage:** each checkpoint is a JSON file named `checkpoint-<step>.json` under `directory`. `save` creates the directory if it doesn't exist.
- **Interrupted writes:** `save` writes to a temp file, flushes it to disk, then renames it into place. A crash mid-save leaves no partial checkpoint, and `load_latest` ignores leftover temp files.
- **Same step twice:** saving the same step again overwrites the earlier checkpoint.
- **Empty directory:** `load_latest` raises `FileNotFoundError` when there is no checkpoint.

Beyond the README, I made `save` reject a `step` that isn't a non-negative int and a `keep` below 1 with `ValueError`.