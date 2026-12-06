I've written `checkpoints.py` using only the standard library. I ran one ad-hoc check and it passed: on an empty directory `load_latest` returned `None`. I then saved steps 1, 5, 3, 10, 7 and 10¹² with `keep=3`. Only steps 7, 10 and 10¹² were left. A separate Python process then loaded step 10¹², and the weights (including `1e-300`) and nested optimizer state came back exactly as saved. I didn't commit any tests.

How it works:
- **Storage:** each checkpoint is one JSON file, `ckpt-<step>.json`, in the directory. The directory is created if it's missing.
- **Interrupted saves:** a save writes to a temporary file first, forces it to disk, then renames it into place in one step. If a run dies mid-save, `load_latest` still finds the previous complete checkpoint, never a half-written file.
- **Return value:** `load_latest` returns a `(weights, step, optimizer_state)` tuple.

Choices the README didn't settle:
- **No checkpoint yet:** `load_latest` returns `None` when the directory is empty or doesn't exist, so a fresh run can tell it should start from scratch.
- **Bad arguments:** `save` raises `ValueError` if `step` is negative or not an int, or if `keep` is less than 1.
- **Saving the same step twice:** the new save replaces the old checkpoint.
- **Saving an older step:** if the step is lower than all `keep` existing checkpoints, the new file is deleted straight away. That's what the README rule says (keep the highest step numbers), but it may surprise you if you ever re-save an older step.

Known limits:
- **Leftover temp files:** a crash during the write step leaves a `.tmp-ckpt-*` file behind. These files are never loaded and nothing cleans them up.
- **One writer at a time:** two processes saving to the same directory at once isn't supported.
- **Float precision:** values round-trip exactly as Python floats. Float types like numpy's would need converting to plain floats first.