Design problems, by name (all read in this session; I did not run the code):

**`minitrain/train.py`**
- `fit_model`: pass-through. It forwards every argument unchanged to `train_epochs`. Remove one of the two. `cli.run_example` calls it with `epochs=1` in a loop, so the extra layer buys nothing.
- `batch_errors`: special case inside a general mechanism. It branches on `task_name == "sensor_drift"` in shared training code. As a result, `task_name` is threaded through `train_epochs`, `fit_model`, `run_example` and `main` (`--task`). The caller should supply an error or loss hook instead. A misspelled task name silently disables the clipping.
- `train_epochs`: takes `task_name` only to pass it on to `batch_errors`. It also hardcodes `clip_gradients(..., 10.0)` in `_finish_terms`, so callers cannot change that value. With no batches it raises `ZeroDivisionError` on `total / len(batches)`.
- `_accumulate_terms`, `_finish_terms`: split for size. They are single-caller helpers that pass `sums_w`, `sum_b`, `n` and `width` back and forth, and can't be read without `train_epochs`. `_finish_terms` also hides a mutation of `model`. `_accumulate_terms` returns an anonymous tuple. The gradient is the model's own knowledge and belongs with `LinearModel`.
- `Momentum.step` and `SGD.step` take `params` and `grads` as positional lists, with the model's bias appended as a last element by convention. `train_epochs` and `_finish_terms` rely on that convention, so it is leaked knowledge. `Momentum` keys its velocity by index, which makes it silently stateful.
- `make_optimizer` with `OPTIMIZERS`: a registry with one string-keyed call site. It passes only `lr`, so it cannot configure `beta`. It is a hypothetical seam, but the unknown-name error is handled sensibly.
- `LossTracker`: a flag plus repeated checks. `started` and `best=None` are tested in `update`, `should_stop` and `summary`. Initialising `best` to `inf` would let the empty case use the normal path. `update` and `should_stop` have no docstrings. It counts epochs, but the docstring says "updates".
- `clip_gradients`: not a design flaw. Its comments only restate the code and should be deleted.
- `cosine_schedule`: `min_lr` is a parameter no caller sets. It mutates nothing, but `run_example` has to set `optimizer.lr` from outside (see below).

**`minitrain/cli.py`**
- `run_example`: does too many jobs: loading, splitting, normalising, batching, the training loop, checkpoint rotation, early stopping, printing and metrics. It also has several hidden effects: it prints, and it deletes the run directory (see `RunDirectory`).
  - It mutates `optimizer.lr` from outside, so scheduling knowledge leaks across the module seam.
  - It works around `fit_model` by calling it one epoch at a time, which is why the `epochs` parameter on `fit_model` and `train_epochs` is pointless.
  - It passes hardcoded `0.2`, `seed=0`, `8` and `"momentum"`, which no caller can change.
  - `task_name=""` is a parameter that exists only to feed `batch_errors`.
  - It calls `compute_metrics` twice, and `val_mae` is computed but not stored in `metrics.jsonl`.
  - It lives in `cli.py`, so the training pipeline can't be reused or tested without the CLI module.
- `LoggingSink`: a single implementation of the sink seam. It is a hypothetical seam, and the module needs only a logging call.
- `main`: unpacks the anonymous 4-tuple from `run_example` and recomputes `n` from it.

**`minitrain/data.py`**
- `FeatureStats` and `FeatureTransform`: split by step order. Fitting and applying standardisation share one piece of knowledge, and `run_example` has to hand `stats.means` and `stats.stds` from one to the other. Merge them into one `Standardizer` with `fit` and `apply`. `FeatureStats` also crashes on empty `rows` (`rows[0]`).
- `make_batches(examples, batch_size, num_examples)`: `num_examples` is a parameter the function can compute with `len(examples)`. Callers can pass an inconsistent value, which can silently drop examples or produce empty batches.
- `FEATURES` and `TARGET`: the column names are a fact owned by `data.py`, but `model.weight_report` repeats them (below). `load_examples` also hardcodes the schema, so it can't load a different CSV.
- `train_val_split`: low-severity issue. With a small dataset, `int(len * frac)` can give an empty validation set, and `compute_metrics` then divides by zero.

**`minitrain/model.py`**
- `weight_report`: leaked knowledge. It repeats the feature names `["hours", "temperature", "load"]`, which `data.FEATURES` already owns. Add or remove a feature, and the report silently mislabels weights because `zip` truncates.
- `compute_metrics`: returns an anonymous tuple `(mse, mae, worst, n)` that callers unpack by position (`cli.py:51` ignores two fields with `_`). Return named fields. It also divides by zero on empty `examples`.
- `LinearModel`: the model's `weights` and `bias` are public and mutated by three outside modules: `_finish_terms`, `load_checkpoint` and `save_checkpoint`. The gradient and the update belong with the model. `predict_row` re-checks the length for every row on the hot path.

**`minitrain/storage.py`**
- `RunDirectory.__init__`: hidden effect. A constructor that runs `shutil.rmtree` on `root` and creates the directory. A user who passes `--run-dir` pointing at an existing directory loses its contents, with no warning. The README and usage text don't mention this.
- `delete_checkpoint`: raises when the file is already absent. The natural meaning is "ensure it is absent". Callers need only the end state.
- `append_metrics`: swallows errors with a bare `except Exception: pass`, so a full disk or bad path silently drops metrics. Handle it once near the top of the run loop, or let it propagate.
- `save_checkpoint`, `load_checkpoint`: they write and read `model.weights` and `model.bias` directly, so the checkpoint format knowledge sits outside the model. `load_checkpoint` mutates its argument and also returns the step. Rotation (save, then delete the previous one) lives in `run_example` rather than here. Neither function writes atomically, so a crash mid-write leaves a corrupt checkpoint, which matters because the previous one is deleted right after.
- `RunDirectory.metrics_path` and `checkpoint_path`: the module is a thin path-builder next to free functions that take paths. Together they form a split interface that is shallow, with callers combining the two.

**Highest-impact fixes** (my judgement): remove the `task_name` special case, merge `FeatureStats` and `FeatureTransform`, break `run_example` into a deep `train(...)` module that is separate from the CLI, make `RunDirectory` stop deleting data silently, and stop `append_metrics` from swallowing errors.