I implemented `checkpoints.py` with `save` and `load_latest` as described in the README. I ran a quick manual check, and it behaved as expected. I didn't add a test file.

In the check I saved steps 1, 2, 10, 3, 100 and 9 in that order, with the default `keep=3`. Only steps 9, 10 and 100 were left, so the newest are chosen by step number and not by save order. A second Python process then called `load_latest` on that directory and got back step 100 with the same weights and optimizer state that were saved.

How it works:
- **Storage:** each checkpoint is a JSON file named `checkpoint-<step zero-padded to 12 digits>.json`.
- **Writes:** each file is written to a temp file, flushed to disk, then renamed into place. A crash mid-save should not leave a half-written checkpoint, though I did not test a crash.
- **Return value:** `load_latest` returns `(weights, step, optimizer_state)`.

Decisions the README didn't cover:
- `load_latest` raises `FileNotFoundError` if the directory has no checkpoints.
- `save` raises `ValueError` for a negative or non-int `step`, or for `keep < 1`.
- Saving the same step twice overwrites the earlier file.

Because it uses JSON, tuples come back as lists, and optimizer-state dict keys come back as strings. That fits the "JSON-compatible values" the README specifies.