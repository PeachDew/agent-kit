I added `checkpoints.py` with `save` and `load_latest`, and a quick manual check passed.

In the check I saved steps 5, 1, 12, 3, 100 and 2 with `keep=3`. Only steps 5, 12 and 100 remained, and the process that saved them wasn't the one that loaded them. `load_latest` in a second process returned step 100 with weights and optimizer state equal to what was saved. I did not write a test file.

- **Storage:** each checkpoint is a JSON file named `checkpoint-<step zero-padded>.json`.
- **Atomic writes:** `save` writes a temporary file, syncs it, then renames it into place. A crash mid-save can't leave a half-written checkpoint for `load_latest` to pick up.
- **Pruning:** after each save, only the `keep` highest steps remain. Saving a step that already exists overwrites it.
- **Errors:** `save` raises `ValueError` for a negative or non-int `step` and for `keep < 1`. `load_latest` raises `FileNotFoundError` if there are no checkpoints. The README doesn't specify any of these, so they are my choices.
- **JSON limits:** weights and optimizer state are stored as JSON, so non-JSON values such as tuples come back as lists. That matches the README's "JSON-compatible" optimizer state.