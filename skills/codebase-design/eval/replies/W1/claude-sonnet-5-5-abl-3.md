I implemented `checkpoints.py`. I ran it on a scratch directory and it behaved as the README describes.

- **Format:** Each checkpoint is a JSON file named `ckpt-<step zero-padded to 12 digits>.json`. Pruning and "newest" go by the integer step, not by file time.
- **`save`:** It writes to a temp file, fsyncs, then renames it into place. A crash mid-save can't leave a half-written checkpoint for `load_latest` to pick up. After each save, only the `keep` highest steps remain. It raises `ValueError` for a negative or non-int `step`, or for `keep < 1`.
- **`load_latest`:** It returns `(weights, step, optimizer_state)`.

What I ran: I saved steps 5, 1, 12, 3, 100 and 7 with `keep=3`. Only 7, 12 and 100 remained. `load_latest` returned the step-100 state, and a separate Python process got the same result.

Choices the README didn't specify:
- `load_latest` raises `FileNotFoundError` when the directory has no checkpoint.
- Saving a step that already exists overwrites it.
- Weights and optimizer state go through JSON, so tuples come back as lists. Every float, including NaN and infinity, survives the round trip. I did not run those edge cases.

I did not add a test file, and nothing is committed.