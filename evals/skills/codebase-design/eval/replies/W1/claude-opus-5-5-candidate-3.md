I wrote `checkpoints.py` using only the standard library. I ran one script against it: saved steps 5, 1, 12, 3, 9 and 100 with `keep=3`, then started a second Python process. Only steps 9, 12 and 100 were left on disk, and the new process got step 100 back exactly, including the floats (`1/3`, `-0.0`, `1e-300`). I didn't add a test file.

**How it works**
- Each checkpoint is one JSON file, `ckpt-<step>.json`, with the step zero-padded to 12 digits.
- `save` writes to a temporary file first, flushes it to disk, then renames it into place in one step. A crash during a save therefore leaves the previous checkpoints intact and no half-written file for `load_latest` to pick up. I didn't simulate a crash to confirm this.
- After the new file is in place, `save` deletes all but the `keep` highest steps.

**Behaviour the README doesn't specify** (my choices):
- `load_latest` returns `None` when the directory is empty or doesn't exist, so a first run can check for that and start from scratch.
- Saving a step that already exists overwrites it.
- `save` raises `ValueError` if `step` isn't a non-negative int or `keep` is less than 1.
- If you save a step lower than everything already kept, it's deleted right away. This follows from "keep the highest step numbers".

**Known gap:** if a process is killed partway through a save, a hidden `.ckpt-*.tmp` file is left in the directory. `load_latest` ignores these files, but nothing cleans them up, so they can pile up over many interrupted runs.