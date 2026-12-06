I've written `checkpoints.py`. Each checkpoint is one JSON file named `ckpt-<step>.json` in the target directory. I tested it with a quick script and didn't add a test file:

- **Pruning:** after saving steps 5, 1, 10, 7, 3, 12, then 20 with `keep=3`, only steps 10, 12 and 20 were left.
- **Loading in a new process:** a separate Python process called `load_latest` and got back exactly what was saved, including floats like `1/3` and `1e-300`.
- **Bad input:** `save` with step `-1` raised `ValueError`.

I didn't test interrupting a save partway through.

**Design choices the README didn't settle:**
- **Interrupted saves:** each save goes to a temporary file, is flushed to disk, then renamed into place. A crash mid-save can't leave a half-written file for `load_latest` to pick up.
- **Return value:** `load_latest` returns a tuple `(weights, step, optimizer_state)`. If the directory is empty or doesn't exist it returns `None`, so a fresh run can do `if (state := load_latest(d)) is None: start fresh`.
- **Saving the same step twice** replaces the earlier checkpoint.
- **Saving a lower step:** if you save a step lower than the `keep` newest already there, that new checkpoint is deleted straight away, because the README keeps only the highest steps.
- **Validation:** `step` must be a non-negative int and `keep` must be at least 1, otherwise `save` raises `ValueError`. The state is converted to JSON before anything touches the disk, so bad input leaves no files behind.

**What JSON changes on the way back:** lists come back as lists, so tuples become lists. Non-string dict keys in the optimizer state come back as strings. Both fit the README's "JSON-compatible" wording.