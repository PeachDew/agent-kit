I implemented `checkpoints.py` with `save` and `load_latest`, using only the standard library. I ran a quick check, not a test suite, and it passed.

- **Check run:** I saved steps 5, 1, 10, 2 and 7 with `keep=3`, so they arrived out of order. Only steps 5, 7 and 10 remained. `load_latest` returned step 10 with the weights and optimizer state equal to what I saved. A second, separate Python process loaded the same directory and also got step 10.
- **Storage:** each step is one JSON file, `checkpoint-<12-digit step>.json`, so files sort by step.
- **Interrupted saves:** a save writes to a temporary file, syncs it to disk, then renames it into place. A crash mid-save can't leave a half-written checkpoint for `load_latest` to pick up.
- **Pruning:** after each save, only the `keep` highest steps remain, whatever order they were saved in.
- **Re-saving a step:** saving a step that already exists replaces it.

Two choices go beyond the README:
- `load_latest` raises `FileNotFoundError` when the directory has no checkpoints.
- `save` raises `ValueError` for a negative or non-int `step`, or for `keep` below 1.

I haven't tested a crash mid-save or non-finite floats (NaN, infinity). Python's `json` module accepts them by default, but I didn't run them through a save and load.