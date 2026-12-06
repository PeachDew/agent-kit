I added `checkpoints.py` (standard library only). I checked it with one quick script, and I wrote no test files.

**Check run:** I saved steps 5, 1, 9, 3, 7 in that order with `keep=3`. Only steps 5, 7 and 9 were left, and `load_latest` returned step 9 with the weights and optimizer state I had saved. I ran this from a new process, which covers the "outlives the process" requirement. A `load_latest` on a missing directory raised `FileNotFoundError`. The first run, with `python3 -I`, failed on the import because `-I` drops the working directory from the path. I reran with `PYTHONPATH=.`.

I did not test a crash in the middle of a write. I also did not test invalid `step` or `keep` values, which raise `ValueError`.

**How it works:**
- Each save writes `checkpoint-<step zero-padded to 12 digits>.json`.
- The file is written to a temp file, flushed to disk, then renamed. A crash mid-save can't leave a half-written file that `load_latest` would pick up.
- After each save, the oldest checkpoints beyond `keep` are deleted. Because the cutoff is by step number, saving a lower step than the current highest gets pruned first.
- `load_latest` returns a tuple `(weights, step, optimizer_state)`.

**Choices the README didn't specify:**
- `load_latest` raises `FileNotFoundError` when there is no checkpoint.
- `save` raises `ValueError` for a negative or non-int `step`, or for `keep < 1`.
- Saving the same step twice overwrites the earlier file.
- Weights and optimizer state go through JSON. Tuples come back as lists, and `NaN` and infinity values round-trip.