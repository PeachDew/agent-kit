I've written `checkpoints.py` and tested it with a throwaway script; I didn't add a test file.

**How it works.** Each checkpoint is one JSON file named after its step (`ckpt-000000000010.json`). A save writes to a temporary file, forces it to disk, then renames it into place. If a run is interrupted partway through a save, it never leaves a half-written checkpoint for `load_latest` to pick up. After each save, all but the `keep` highest-step checkpoints are deleted.

**What I checked.**
- **Pruning:** I saved steps 5, 1, 10, 3 and 7 with `keep=3`, and only 5, 7 and 10 remained.
- **Restart:** a separate Python process called `load_latest` and got step 10 back with its weights and optimizer state unchanged. That included exact floats such as `1e-300` and `inf`.

**Choices the README doesn't cover:**
- `load_latest` returns `(weights, step, optimizer_state)` and raises `FileNotFoundError` if the directory has no checkpoints.
- Saving a step that already exists replaces that checkpoint.
- Pruning goes by step number, not save order. A save with a lower step than the `keep` newest is deleted straight away. In the test, step 3 saved after step 10 was removed at once.
- `step` must be an int of 0 or more and `keep` an int of 1 or more; anything else raises `ValueError`.

**JSON caveat:** non-string dict keys in the optimizer state, such as `{0: ...}`, come back as strings (`{"0": ...}`). Tuples come back as lists. If optimizer states can contain these, `load_latest` won't return exactly what was saved.

I didn't test crash safety by actually killing a process mid-save. I also didn't test multiple processes saving to the same directory at once, which isn't supported.