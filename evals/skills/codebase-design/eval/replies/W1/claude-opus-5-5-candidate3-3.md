I added `checkpoints.py` and ran it against an ad-hoc script. It saved steps 5, 1, 12, 3, 100 and 7 with `keep=3`. Only steps 100, 12 and 7 were left on disk. A separate Python process then called `load_latest` and got back step 100 with the same weights and optimizer state that were saved. I didn't add a test file. I also didn't test an interruption partway through a save.

How it works:
- Each checkpoint is a JSON file named `step-<n>.json`. Python's `json` module reads floats back as exactly the same values.
- A save writes to a temporary file, forces it to disk, then renames it into place. If a run is interrupted mid-save, `load_latest` never sees a half-written checkpoint.
- Pruning sorts by step number, not by when the file was written. If you save a step lower than the `keep` newest, that save is deleted straight away. That follows the README's "highest step numbers" rule.

Choices the README didn't settle:
- **What `load_latest` returns:** a `Checkpoint` named tuple with fields `weights`, `step` and `optimizer_state`.
- **No checkpoints yet:** if the directory is empty or doesn't exist, `load_latest` returns `None` rather than raising an error, because that is the normal state for a fresh run.
- **Invalid input:** `save` raises `ValueError` if `step` is not a non-negative int or `keep` is less than 1. It raises `TypeError` if the state can't be stored as JSON, and in that case it writes nothing to disk.
- **Same step saved twice:** the second save replaces the first.