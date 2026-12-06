I read every file in the package (`cli.py`, `data.py`, `model.py`, `storage.py`, `train.py`). I didn't run any code, so this review comes from reading alone. The list runs from most to least serious.

## Serious problems

**`RunDirectory`** (`minitrain/storage.py:7`)
- The docstring says it holds "Paths for the files of one training run", but the constructor calls `shutil.rmtree(root)` on any existing directory. So `--run-dir ~/results` silently deletes whatever was in that folder. A class that computes paths shouldn't delete anything; at most, refuse a non-empty directory.
- Apart from that deletion, it only builds two path strings. The real job, keeping only the latest checkpoint, lives in `run_example`, which calls save, delete-previous, and tracks `previous` by hand. `RunDirectory` should own that job (for example `run.save_checkpoint(model, epoch)` keeping only the latest). Then the free functions `save_checkpoint` and `delete_checkpoint` drop out of the interface.

**`append_metrics`** (`storage.py:49`)
- `except Exception: pass` hides every failure: a disk-full error, a bad path, or a value that can't be turned into JSON. The run reports success while `metrics.jsonl` is missing or partly written. If losing metrics really is acceptable, catch `OSError` and log it.

**`batch_errors`** (`train.py:68`), and the `task_name` parameter that reaches it
- It contains a hidden special case: if `task_name == "sensor_drift"`, errors are clipped to [-1, 1]. To get there, `task_name` passes through `main` → `run_example` → `fit_model` → `train_epochs` → `batch_errors`, and none of those functions use it themselves. A misspelled `--task` gives a different loss with no error.
- The clipping also changes the training loss that `run_example` reports and uses for early stopping, so loss values from different tasks can't be compared.
- What varies here is the loss function, or an error-clip limit. Pass that in directly instead of a task name string.

**`run_example`** (`cli.py:24`)
- It does too many jobs:
  - loading the CSV and splitting it
  - normalization, with manual unzip and re-zip
  - choosing hyperparameters
  - the epoch loop
  - learning-rate scheduling
  - early stopping
  - checkpoint retention
  - three different output channels: `sink`, the metrics file, and `print`
- Specific design problems:
  - Several values are fixed inside the function and can't be changed by callers: validation fraction 0.2, seed 0, batch size 8, `"momentum"`, patience 5, clip norm 10.0 (that one is in `_finish_terms`).
  - It sets `optimizer.lr` from outside, so the optimizer's internal state becomes part of how the two talk to each other.
  - It calls `fit_model(..., epochs=1, ...)` and runs its own epoch loop. That makes the `epochs` parameter of `train_epochs`, and the history list it returns, dead weight. Training-loop logic is now split between `train.py` and `cli.py`.
  - The sink and the metrics file get different sets of metrics (`val_mae` goes only to the sink).
  - A library-style function calls `print`, so it can't be used quietly or tested without capturing stdout.
  - The name doesn't say what it does. It trains a model; it doesn't "run an example".

## Shallow modules and pass-throughs

**`fit_model`** (`train.py:144`)
- It forwards to `train_epochs` with the same arguments. If you delete it, nothing gets more complex. Two public names for one thing make readers wonder which one to call.

**`_accumulate_terms` / `_finish_terms`** (`train.py:126`, `136`)
- The gradient calculation is cut at an arbitrary point. One function computes sums, the other divides by `n`, clips, steps the optimizer, and assigns the model's fields. "terms" tells the reader nothing.
- `_finish_terms` has the fixed clip norm of 10.0 and changes the model by writing `model.weights` and `model.bias` directly.
- A natural split would be `gradients(model, xs, errors) -> list` (a pure function) and one update step that applies the result.

**`FeatureStats` + `FeatureTransform`** (`data.py:32`, `45`)
- These are two classes for one idea, standardization. The caller has to build stats, then copy `stats.means` and `stats.stds` into the transform. Nothing else uses either class alone.
- `apply` takes bare feature rows, but every caller holds `(features, target)` pairs. So `run_example` unzips and re-zips the data twice.
- One `Standardizer.fit(rows)` with an `apply` that works on examples would hide all of this.
- The constructor also fails with an `IndexError` on empty input (`rows[0]`), and the docstring doesn't mention it.

**`make_batches(examples, batch_size, num_examples)`** (`data.py:59`)
- `num_examples` repeats `len(examples)`. If it is smaller, examples are silently dropped. If it is larger, empty batches appear, and `train_epochs` then crashes with a `ZeroDivisionError` at `len(errors)`. The only current caller passes `len(train_set)`, so this can't happen today. Remove the parameter.

## Interface leaks and duplicated knowledge

**`compute_metrics`** (`model.py:23`)
- It returns a positional 4-tuple `(mse, mae, worst, n)`, so callers have to remember the order (`mse, mae, _, _ = ...`). `run_example` passes that same tuple to `main`. Adding a metric would break every caller.
- A dict or named tuple fixes this. A dict would also match what `sink.record` and `append_metrics` already take.

**`weight_report`** (`model.py:33`)
- It hard-codes `["hours", "temperature", "load"]`, a copy of `data.FEATURES`. If a feature is added or reordered, the report silently labels weights wrong, because `zip` truncates without raising. Pass the names in.

**`save_checkpoint` / `load_checkpoint`** (`storage.py:24`, `30`)
- Both read and write `model.weights` and `model.bias` directly, so the storage code depends on the model's field names. `load_checkpoint` also changes the model passed in, where it could return state. Nothing calls it.
- `LinearModel` has no way to get or set its own state, so these functions and `_finish_terms` all reach into its fields.

## Minor problems

- **`LossTracker`** (`train.py:76`): `patience` is configuration, but it is passed on every `should_stop` call rather than once in the constructor. `started` means the same as `best is not None`.
- **`make_optimizer` / `OPTIMIZERS`** (`train.py:32`): the registry is a seam nothing uses. The only caller hard-codes `"momentum"`, the CLI offers no option, and `beta` can't be passed through the factory.
- **`clip_gradients`** (`train.py:52`): the design is fine, but every line has a comment that restates the code ("take the square root of the total"). The comments add only noise.

## No problems found

These look fine: `LoggingSink`, `LinearModel.predict_row`, `load_examples`, `train_val_split`, `cosine_schedule`, `SGD`, `Momentum`, and `main`. The one exception is that `--run-dir` inherits the deletion from `RunDirectory`.