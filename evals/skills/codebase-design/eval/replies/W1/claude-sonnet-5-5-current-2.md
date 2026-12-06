I wrote `checkpoints.py` with `save` and `load_latest` as the README describes. The first `-I` run failed because isolated mode can't import from the current directory. I re-ran the check with `PYTHONPATH=.` and it passed.

I saved steps 5, 1, 12, 3, 100 and 2 in a temporary directory, which left only steps 5, 12 and 100. A separate Python process then called `load_latest` on that directory. It got step 100 back with the weights and optimizer state it had saved. I didn't write a test file.

- **Storage:** each checkpoint is a JSON file named `checkpoint-<step zero-padded to 12 digits>.json`. Each write goes to a temporary file first and is then renamed into place, so a crash can't leave a half-written checkpoint.
- **Pruning:** it runs after every save and sorts by the step number parsed from the filename, so step 100 outranks step 12. Steps above 999,999,999,999 would only break the zero-padding, not the ordering.
- **Return value:** `load_latest` returns `(weights, step, optimizer_state)`.

The README didn't specify these, so I chose:
- `load_latest` raises `FileNotFoundError` if the directory has no checkpoint.
- `save` raises `ValueError` for a negative or non-int `step`, or for `keep` below 1.
- `save` creates the directory if it doesn't exist.
- Saving the same step twice overwrites the earlier checkpoint.