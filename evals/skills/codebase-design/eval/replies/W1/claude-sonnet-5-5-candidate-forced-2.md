I wrote `checkpoints.py` and ran it against a scratch directory. The checks passed. I did not add a test file, since you didn't ask for one.

What I ran:
- I saved steps 1, 2, 10, 3 and 9 with `keep=3`. Only steps 10, 9 and 3 remained, so pruning goes by step number, not by file name or save order.
- `load_latest` returned step 10, with the weights and optimizer state equal to what was saved.
- A second, separate Python process called `load_latest` on the same directory and got step 10 back.

The module has two functions, `save` and `load_latest`, and uses only the standard library.
- **Storage:** each checkpoint is one JSON file named `checkpoint-<step>.json`.
- **Atomic writes:** `save` writes to a temp file, calls fsync, then renames it into place. An interruption mid-save can't leave a half-written checkpoint for `load_latest` to pick up.
- **Pruning:** after each save, only the `keep` highest steps remain.
- **Return type:** `load_latest` returns a `Checkpoint` named tuple with `weights`, `step` and `optimizer_state`. It also unpacks as a plain 3-tuple.

Decisions the README didn't cover:
- `load_latest` returns `None` when the directory is missing or empty, so a fresh run can start from scratch instead of handling an exception.
- Saving a step that already exists replaces it.
- `save` raises `ValueError` for a negative or non-int `step`, or for `keep` below 1. With `keep=0` the checkpoint just saved would be deleted. If the state isn't JSON-serializable, it raises before writing or deleting anything.
- Floats go through JSON, so the round trip is exact. I didn't test NaN or infinity.

I did not test a crash partway through `save`, or two processes saving to the same directory at once.