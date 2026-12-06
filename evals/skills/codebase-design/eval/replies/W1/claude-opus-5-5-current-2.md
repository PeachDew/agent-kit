I've added `checkpoints.py`, which provides `save` and `load_latest` using only the standard library. I tested it once by hand: I saved steps 5, 1, 100, 20, 3 and 7 with `keep=3`, and only 7, 20 and 100 were left. A separate Python process then called `load_latest` and got back step 100 with the same weights and optimizer state that were saved, including floats like `1/3` and `1e-300`. I didn't add a test file.

How it works:
- **Format:** each checkpoint is one JSON file, `ckpt-<step>.json`. Python floats come back exactly through JSON.
- **Safe against interruption:** each save goes to a temporary file, is forced to disk, then renamed into place. A crash during a save leaves the previous checkpoints untouched instead of a half-written newest one. Old checkpoints are deleted only after the new one is in place.

Choices the README doesn't cover:
- **No checkpoint yet:** `load_latest` returns `None`, so a first run can tell it has nothing to resume from. It returns a tuple `(weights, step, optimizer_state)` otherwise.
- **Same step twice:** saving a step that already exists replaces it.
- **Bad arguments:** a `step` that isn't a non-negative int, or a `keep` below 1, raises `ValueError`.

One consequence of "keep the highest steps" as the README defines it: a save with a lower step than the `keep` newest ones is deleted straight away. If a run ever restarts from an earlier step while newer checkpoints are still in the directory, its saves won't survive until it passes them.