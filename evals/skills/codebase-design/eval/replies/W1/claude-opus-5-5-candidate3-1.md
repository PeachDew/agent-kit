I've written `checkpoints.py`. I checked it with a two-process run. The first process saved steps 5, 1, 10, 2 and 7 in that order with `keep=3`, and only steps 5, 7 and 10 were left afterwards. A second, new process then called `load_latest` and got step 10 back with exactly the weights and optimizer state that were saved, including the float 1/3. A missing directory returned `None`. I didn't add a test file.

**Choices the README doesn't cover:**
- **Return value:** `load_latest` returns a `Checkpoint` named tuple with `weights`, `step` and `optimizer_state`, so `w, s, o = load_latest(d)` also works.
- **Nothing saved yet:** if the directory is missing or holds no checkpoints, `load_latest` returns `None`, so a first run can treat "nothing to resume" as a normal case.
- **Interrupted saves:** each save is written to a temporary file, forced to disk, then renamed into place, and old checkpoints are deleted only after that. If a run dies mid-save, the previous newest checkpoint is still there and complete. I haven't tested an actual crash during a save.
- **File format:** one JSON file per step, named `checkpoint-<step>.json`. Floats come back exactly as saved.
- **Bad input:** a negative or non-int `step`, or a `keep` below 1, raises `ValueError`. A state that can't be written as JSON raises `TypeError` before anything is written to disk. Saving a step that already exists overwrites it.

One limitation: if two processes save to the same directory at the same time, one may delete checkpoints the other expects to keep. I assumed one training run per directory.