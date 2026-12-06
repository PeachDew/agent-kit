I added `checkpoints.py`, which uses only the Python standard library. I ran a smoke test on Python 3.14.6 and it passed. I didn't add a test file, since none was requested.

**How it works**
- **Storage:** each checkpoint is one JSON file, `ckpt-<step>.json`, in the directory. Python's `json` reads floats back exactly as they were written, so the loaded weights match the saved ones.
- **`save`:** creates the directory if it doesn't exist. Each save is written to a temporary file, forced to disk, then renamed to its final name. So if a run is killed partway through a save, it never leaves a half-written checkpoint that `load_latest` would then pick up. After the save, it deletes every checkpoint outside the `keep` highest steps. Saving a step that already has a checkpoint overwrites it.
- **`load_latest`:** returns the tuple `(weights, step, optimizer_state)` from the checkpoint with the highest step.

**What the smoke test showed**
- Saving steps 5, 1, 20, 3, 10, 7 with `keep=3` left only 7, 10 and 20.
- A second Python process called `load_latest` on the same directory and got step 20's weights, step number and optimizer state back unchanged, including a nested dict and a very small float (`1e-300`).
- An empty directory returned `None`.

**Choices the README doesn't settle**
- **Nothing saved yet:** `load_latest` returns `None` if the directory has no checkpoints or doesn't exist, so a fresh run can check for `None` instead of catching an error.
- **Invalid arguments:** a negative or non-int `step`, or a `keep` below 1, raises `ValueError`.
- **Restarting from an earlier step:** if you save a step lower than the `keep` newest ones already there, it is deleted straight away. That is what the README's rule ("the highest step numbers remain") says. For example, with `keep=2` and steps 10 and 20 on disk, saving step 2 removed it at once.
- **Temporary files:** if a save is killed after the temporary file is created but before the rename, a hidden `.tmp-ckpt-*.json` file can be left in the directory. `load_latest` ignores these, but nothing deletes them.

I didn't test the save actually being interrupted mid-write; the claim that it leaves no partial checkpoint rests on how the code is written.