I added `checkpoints.py`, which uses only the Python standard library. I ran a quick script against it but did not add a test file. That run confirmed:

- After saves at steps 9, 10, 2, 100 and 11 with `keep=3`, only steps 10, 11 and 100 remained. Steps are compared as numbers, so step 100 counts as newer than step 11.
- `load_latest` returned weights, step and optimizer state equal to what was saved, including floats like `1/3` and `1e308`.
- A separate Python process calling `load_latest` on the same directory got the step-100 state back.

**Design:**
- **Storage:** each checkpoint is one JSON file, `checkpoint-<step>.json`.
- **Interrupted saves:** a save writes to a temporary file, forces it to disk, then renames it into place. If the process dies mid-save, `load_latest` never reads a half-written file. I did not test this by killing a process during a save.
- **Old checkpoints:** they are deleted only after the new one is fully written.

**Choices the README doesn't cover:**
- `load_latest` returns the tuple `(weights, step, optimizer_state)`. If the directory has no checkpoints, or doesn't exist, it raises `FileNotFoundError`.
- `save` raises `ValueError` if `step` is not a non-negative int or `keep` is less than 1.
- Saving a step that already exists overwrites it.
- If you save a step lower than the `keep` newest ones, it is deleted straight away. That follows from "only the `keep` newest checkpoints (the highest step numbers) remain", but it could surprise a run that restarts from an earlier step.
- A temporary file left behind by a hard kill (`.tmp-checkpoint-*`) is ignored, but nothing deletes it.