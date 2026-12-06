I read all five modules and ran two checks: `make_batches` with an inconsistent count, and the CLI pointed at a non-empty `--run-dir`. Both results are below. Everything else is from reading the code. The list is ordered by severity.

## Serious

**`storage.RunDirectory`**
- The docstring says it is "Paths for the files of one training run", but `__init__` runs `shutil.rmtree(root)` when the directory already exists.
- A class that looks like it only builds paths deletes user data when you create it.
- **Verified:** I put a `keep.txt` in a directory and passed it as `--run-dir`. After the run, only `metrics.jsonl` and `step-000029.json` were left.
- Deleting anything should be an explicit, named operation, or the class should refuse a non-empty directory.

**`cli.run_example`**
- The name is misleading: this is the whole training pipeline, not an "example".
- It does many jobs in one function:
  - splitting the data and normalising the features
  - the epoch loop and the learning-rate schedule
  - early stopping and checkpoint retention
  - two separate metrics outputs
  - printing to stdout
- It hardcodes choices a caller cannot change: validation fraction 0.2, seed 0, batch size 8, `"momentum"`, and patience 5.
- It writes the epoch loop itself because `train_epochs` has no per-epoch hook. It calls `fit_model(..., 1, ...)[-1]` once per epoch and sets `optimizer.lr` from outside.
- Metrics go through two paths with different keys. The `sink` gets `val_mae`; `append_metrics` does not. The sink seam exists, but the file writer bypasses it instead of being a second adapter.
- It reports through `sink` and also calls `print` directly (`weight_report`, `tracker.summary()`).
- Early stopping is based on **training** loss, not validation loss. It also returns the last model rather than the best one. That is my reading of the intent; whether it is a bug depends on what was meant.

**`train.batch_errors` (and the `task_name` parameter)**
- One dataset's behaviour (`"sensor_drift"` clips errors to ±1) is a string check buried in the training loop.
- To get there, `task_name` is passed through `main → run_example → fit_model → train_epochs → batch_errors`.
- Adding another task means editing the inner loop. A loss or error function passed in as a parameter would make this a real seam.

**`storage.append_metrics`**
- `except Exception: pass` drops every failure silently, including disk full, permission errors, and serialisation bugs.
- A run can finish with no metrics file and no warning.

## Moderate

**`train.fit_model`**
- It is a pure pass-through to `train_epochs`, with the same parameters and the same return value.
- It fails the deletion test: removing it removes no complexity. Two public names do one thing.

**`train._accumulate_terms` / `train._finish_terms`**
- The names hide what they do. They are "compute the MSE gradient" and "clip, step the optimizer, write the parameters back".
- `_finish_terms` hardcodes `clip_gradients(grads, 10.0)`, so callers cannot see or configure the clip threshold.

**`data.FeatureStats` + `data.FeatureTransform`**
- Fitting and applying are split across two classes. The caller has to move `stats.means` and `stats.stds` from one to the other by hand.
- `apply` takes bare rows, not `(features, target)` examples. So `run_example` unzips and re-zips both splits (`cli.py:35-38`).
- One class with `fit(rows)` and `transform(examples)` would remove that work from every caller.

**`data.make_batches`**
- `num_examples` duplicates `len(examples)`, and nothing stops the two from disagreeing.
- **Verified:** passing `len(ex)+8` produced an empty last batch, and `train_epochs` then failed with `ZeroDivisionError`. A smaller value drops data silently.

**`model.weight_report`**
- It hardcodes `["hours", "temperature", "load"]`, a copy of `data.FEATURES`.
- If the feature list changes, the report will mislabel weights without any error.
- The feature names should be a parameter.

**`model.compute_metrics`**
- It returns a positional 4-tuple `(mse, mae, worst, n)`. Callers unpack it by position (`mse, mae, _, _`), so reordering or adding a field breaks them silently.
- The sink takes a dict, so the two metric formats are inconsistent.

**`model.LinearModel`**
- Its parameter layout is defined outside the class. `_finish_terms` builds and splits `weights + [bias]`, and `save_checkpoint` / `load_checkpoint` read and write `.weights` and `.bias` directly.
- Changing how the model stores its parameters means editing three modules.
- `load_checkpoint` does not check that the saved weight count matches the model.

**`train.LossTracker`**
- `started` duplicates `best is None`.
- `patience` is passed on every `should_stop` call instead of once at construction. Patience is configuration, but the interface allows it to change from call to call.

**`train.SGD` / `train.Momentum` / `make_optimizer`**
- The learning-rate schedule works by callers assigning `optimizer.lr` from outside. That is an undocumented part of the interface.
- `make_optimizer` cannot pass `beta` to `Momentum`.

## Minor

- **`storage.delete_checkpoint`**: the `os.path.exists` check is redundant, because `os.remove` already raises `FileNotFoundError`. It also adds a check-then-act race.
- **`train.clip_gradients`**: every line has a comment that repeats the code. It also returns the input list itself when no clipping happens, but a new list otherwise, so whether the result aliases the input is inconsistent.

**No design problems found:** `LoggingSink`, `load_examples`, `train_val_split`, `cosine_schedule`, `predict_row`.