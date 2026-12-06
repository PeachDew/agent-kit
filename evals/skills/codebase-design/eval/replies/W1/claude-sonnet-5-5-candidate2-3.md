I implemented `checkpoints.py` as the README describes, and a quick manual run passed. I didn't add a test file.

In the run I saved steps 5, 1, 12, 3 and 100 with `keep=3`, out of order. Only steps 5, 12 and 100 remained. `load_latest` returned step 100 with the weights and optimizer state equal to what was saved. A second, separate Python process then read step 100 from the same directory.

- **Storage:** each checkpoint is one JSON file named `checkpoint-<12-digit step>.json`. It is written to a temp file, fsynced, then renamed into place, so a crash can't leave a half-written checkpoint.
- **Pruning:** after each save, everything but the `keep` highest steps is deleted. Steps are compared as numbers, not as filename text.
- **`load_latest`:** it returns a `(weights, step, optimizer_state)` tuple.

The README doesn't specify the next three behaviours, so these are my choices:
- `load_latest` raises `FileNotFoundError` if the directory has no checkpoint.
- `save` raises `ValueError` for a negative or non-int `step`, or for `keep < 1`.
- Saving a step lower than the `keep` newest existing steps writes it and then immediately prunes it.

Not checked: failure during a write, and weights containing NaN or infinity. `json` writes those as `NaN` and `Infinity`, which Python reads back, but other tools may not.