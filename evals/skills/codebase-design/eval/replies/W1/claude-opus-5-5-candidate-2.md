I added `checkpoints.py`. Each checkpoint is one JSON file, `ckpt-<step>.json`, in the checkpoint directory.

I ran a smoke test: saved steps 5, 1, 12, 3 and 8 with `keep=3`, then loaded from a second Python process. Only steps 5, 8 and 12 remained, and the second process got back step 12 with the weights and optimizer state exactly as saved, floats included. I did not add a test file, and I did not test what happens if a save is killed partway.

Choices the README leaves open:

- **What `load_latest` returns:** a tuple `(weights, step, optimizer_state)`, or `None` if the directory has no checkpoints, so a fresh run can tell there is nothing to resume.
- **Interrupted saves:** each save is written to a temporary file, synced to disk, then renamed into place. A run killed mid-save can't leave a half-written checkpoint for `load_latest` to pick up. It can leave a stray `.ckpt-tmp-*` file, which is ignored. I chose not to auto-delete these because that could delete a temp file another process is still writing to that directory.
- **Saving a lower step than the ones kept:** the README keeps the highest step numbers, so a checkpoint for a step lower than all the kept ones is written and then deleted straight away.
- **Saving a step that already exists:** the new save replaces the old one.
- **Bad arguments:** `save` raises `ValueError` if `step` is not a non-negative int or `keep` is less than 1.