I've written `checkpoints.py` to match the README. I checked it with one script: one Python process saved steps 5, 1, 10, 7 and 3 with `keep=3`, leaving only steps 10, 7 and 5. A second, separate process then called `load_latest` and got step 10 back exactly as saved, floats included. I didn't add a test file.

**How it works**
- **`save(directory, weights, step, optimizer_state, keep=3)`**: each checkpoint is one JSON file, `step-<n>.json`, and `directory` is created if it doesn't exist.
- **Crash safety:** each checkpoint is written to a temporary file and only then moved into place in one step. If a save is interrupted, the newest complete checkpoint stays loadable and no half-written file is ever read.
- **Pruning:** after each save, it deletes all but the `keep` highest steps.
- **`load_latest(directory)`**: returns `Checkpoint(weights, step, optimizer_state)`, which has named fields but still unpacks as `w, s, o = ...`. It returns `None` when there is no checkpoint or no directory yet, so a first run needs no special handling.
- **Errors:** `save` raises `ValueError` for a negative or non-int `step` and for `keep < 1`. If the state can't be stored as JSON, the error happens before anything is written.

**Choices the README leaves open**
- Saving a step that already exists replaces that checkpoint.
- Because pruning keeps the highest steps rather than the most recent saves, saving a step lower than the `keep` newest deletes it right away. That follows the README's "highest step numbers" literally. It would only matter if you restart from an earlier step on purpose.
- A save cut off by a hard crash can leave a stray `.tmp-*.json` file behind. `load_latest` ignores these files, but nothing deletes them.