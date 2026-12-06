I implemented `checkpoints.py` with `save` and `load_latest`, and a quick manual check passed. I did not add a test file.

In the check I saved steps 1, 2, 10, 3 and 9 with `keep=3`. The directory ended up with steps 3, 9 and 10, so the highest steps were kept even though they weren't saved in order. `load_latest` returned step 10 with the weights and optimizer state it had saved. It reads from disk, so a new process gets the same result. I did not run a separate process or simulate a crash.

- **Storage:** each checkpoint is a JSON file named `checkpoint-<step>.json`. The directory is created if it doesn't exist.
- **Atomic writes:** `save` writes to a temp file, then renames it, so an interrupted save never leaves a partial checkpoint.
- **Pruning:** after each save, only the `keep` highest steps stay. Steps are compared as numbers, not as filename text.
- **Validation:** `save` raises `ValueError` if `step` isn't a non-negative int or `keep` is below 1.
- **Empty directory:** the README doesn't say what `load_latest` should do here, so I made it raise `FileNotFoundError`.
- **Return value:** `load_latest` returns a tuple of `(weights, step, optimizer_state)`.
- **Dependencies:** standard library only.

Saving a step that already exists overwrites that checkpoint.