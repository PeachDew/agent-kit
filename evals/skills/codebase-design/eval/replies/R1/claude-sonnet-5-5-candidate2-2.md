Design problems, by name (file order). I read all of the code but did not run it.

**`minitrain/train.py`**
- `batch_errors`: a special case inside shared code. It branches on `task_name == "sensor_drift"` to clip errors. The clipping belongs to the caller, passed in as an error or loss function. Because of this, `task_name` is threaded through `train_epochs`, `fit_model` and `run_example`, and the CLI exposes it as `--task`.
- `fit_model`: a pass-through. It forwards all its arguments to `train_epochs` unchanged. Delete one of the two.
- `train_epochs`, `_accumulate_terms`, `_finish_terms`: split for size and by step order.
  - The two helpers are called from one place and make no sense apart from it. They share hidden knowledge: the gradient layout is `weights + [bias]`, and the factor of 2 is the MSE derivative.
  - `_finish_terms` also hardcodes `clip_gradients(grads, 10.0)`, a parameter callers cannot change.
  - `_finish_terms` mutates `model` in place, and `train_epochs` mutates it too, which is a hidden effect. The docstring says "in place" for `train_epochs` only.
  - `train_epochs` divides by `len(batches)` and `len(errors)`, so it fails with `ZeroDivisionError` on empty input.
- `LossTracker`: a flag plus repeated checks. `started` and `best=None` are checked in `update`, `should_stop` and `summary`. Initialising `best` to `inf` would make the empty case take the normal path. `summary` returns prose that doubles as a result. `should_stop(patience)` takes patience at every call, though it is really a constructor setting.
- `OPTIMIZERS` and `make_optimizer`: a speculative seam, though a mild one. There are two real adapters (`SGD`, `Momentum`), but the only caller hardcodes `"momentum"`. The string registry adds nothing for the caller. Also, `optimizer.lr` is mutated from outside by the caller to apply the schedule, so the schedule and the optimizer share state through an undocumented field. `Momentum.velocity` is a dict keyed by index where a list would do. It is also stateful across `step` calls, and nothing in the interface says so.
- `clip_gradients`: not a structural problem, but every inline comment restates the line below it. Delete them.

**`minitrain/model.py`**
- `weight_report`: leaked knowledge. It hardcodes `["hours", "temperature", "load"]`, which duplicates `data.FEATURES`. If a column is added or reordered, the report silently mislabels weights, because `zip` truncates.
- `compute_metrics`: an anonymous bundle. It returns a 4-tuple `(mse, mae, worst, n)` that `cli.py` unpacks positionally. It also raises `ZeroDivisionError` on an empty list. A named type with a defined empty result would fix both.

**`minitrain/storage.py`**
- `append_metrics`: swallowed handling. `except Exception: pass` drops metrics silently when the disk is full, the path is bad or a value is not JSON-serializable. A run can finish with no log and no warning. Let it raise.
- `delete_checkpoint`: an error that could be a defined result. Deleting an absent file raises, though "make sure it's gone" is the natural meaning.
- `RunDirectory.__init__`: a hidden effect, and a dangerous one. The constructor does I/O, and it runs `shutil.rmtree(root)` on any existing directory. `--run-dir ~/work` would wipe it. The docstring says only "Paths for the files of one training run."
- `RunDirectory`, `save_checkpoint`, `load_checkpoint`: split by knowledge. The checkpoint filename format lives in `RunDirectory`, and the JSON format lives in free functions that take bare paths. `load_checkpoint` mutates `model` and returns the step. Nothing in the package calls `load_checkpoint` at all, so resume is untested.

**`minitrain/data.py`**
- `FeatureStats` and `FeatureTransform`: split by step order. Fitting and applying a statistic belong together, and the caller has to copy `stats.means` and `stats.stds` from one object into the other. `FeatureStats` also fails with `IndexError` on empty rows.
- `make_batches(examples, batch_size, num_examples)`: a parameter the module could decide. `num_examples` is always `len(examples)`. If a caller passes a different value, it silently truncates or over-reads.
- `load_examples` and `FEATURES`: the column names are module constants, so the loader cannot be reused for other CSVs. This is minor, and I would not change it unless a second dataset appears.

**`minitrain/cli.py`**
- `run_example`: a shallow orchestrator with too many jobs.
  - It splits, standardizes, batches, trains, logs, checkpoints, prunes and reports. Several of these are hardcoded: the 0.2 split, batch size 8, patience 5, and the optimizer `"momentum"`.
  - It prints to stdout from library-level code, a hidden effect, while the docstring promises only "Returns the validation metrics."
  - It calls `fit_model(..., 1, ...)` once per epoch to drive its own loop. That works around the training API, which has no per-epoch hook.
  - The checkpoint pruning logic (keep only the latest) is inline.
  - It computes `compute_metrics` twice, once in the loop and once at the end.
  - `append_metrics` gets `val_mse` but not `val_mae`, while the sink gets both.
  - It sits in `cli.py`, so any non-CLI caller has to import the CLI module.
- `LoggingSink`: a one-adapter seam. It is the only sink, and `sink.record` is the only thing `run_example` needs from it. The seam is hypothetical until a second sink exists. It is the weakest of the findings here.

**Highest impact.** If I had to fix a few, I would start with `RunDirectory.__init__` (data loss), `append_metrics` (silent failure), `batch_errors` (the special case threaded through the whole call chain) and `weight_report` (silent mislabeling).