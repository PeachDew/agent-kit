I read all nine files (about 460 lines). These are the functions and classes with design problems, grouped by file. This is a read-only review; I ran nothing.

## `minitrain/train.py`

- **`batch_errors`**: It branches on `task_name == "sensor_drift"` inside shared code. That is a special case inside a general mechanism. The branch also forces `task_name` through `fit_model`, `train_epochs`, `run_example` and the `--task` CLI flag, and none of those use it for anything else. The caller should supply an error transform or loss, not a task name.
- **`fit_model`**: It is a pure pass-through to `train_epochs` with the same signature and adds nothing. Delete one of them.
- **`train_epochs`, `_accumulate_terms`, `_finish_terms`**: These were split for size and share knowledge across the split.
  - `_accumulate_terms` returns an anonymous `(sums_w, sum_b)` tuple that `_finish_terms` consumes.
  - `_finish_terms` also clips gradients with a hardcoded `10.0` that no caller can change.
  - It also writes `model.weights` and `model.bias` in place, hidden behind a name that says nothing about that.
  - The squared-error gradient (`2*e*x`) is defined here, while the matching MSE is defined separately in `model.compute_metrics`. That is leaked knowledge about the loss, which should have one owner, probably the model.
- **`LossTracker`**: It uses a `started` flag together with `best = None`, and every method re-checks the flag. Starting `best` at `inf` would let the first update go through the normal path. `patience` is passed on each `should_stop` call, although it is really configuration. Its public methods have no interface comments.
- **`clip_gradients`**: Every comment restates the line below it. The interface comment is fine, but the body comments should go.
- **`Momentum` and `optimizer.lr`**: `cli.run_example` sets `optimizer.lr` from outside to apply the schedule. The scheduling contract is therefore implicit and sits with the caller, not in the optimizer or the loop. This is minor.

## `minitrain/data.py`

- **`FeatureStats` and `FeatureTransform`**: These split fitting a statistic from applying it, and each needs the other's knowledge. `cli` has to copy `stats.means` and `stats.stds` into the transform by hand. They should be one object, for example a standardizer with `fit` and `apply`. `FeatureStats` also crashes on empty input, because it reads `rows[0]`.
- **`make_batches`**: The `num_examples` parameter is always `len(examples)`, so the module could compute it. A caller passing the wrong number would get silently wrong batches.

## `minitrain/model.py`

- **`compute_metrics`**: It returns an anonymous 4-tuple `(mse, mae, worst, n)`. `cli` unpacks it by position, and `run_example` discards two of the fields with `_`. Named fields would fix that. It also divides by zero on an empty list. `train_val_split` can produce an empty validation set, because `n_val = int(len * 0.2)` is 0 for fewer than 5 rows.
- **`weight_report`**: It hardcodes `["hours", "temperature", "load"]`, a second copy of `data.FEATURES`. The two lists can drift apart, and `zip` would silently truncate. The model also has no way to know its feature names, so the report belongs with whoever holds the names.

## `minitrain/storage.py`

- **`RunDirectory.__init__`**: The constructor runs `shutil.rmtree` on an existing directory, and neither the class docstring nor any other documentation mentions it. This is a destructive hidden effect. A user who passes `--run-dir ~/work` loses that directory. Apart from that, the class only builds paths.
- **`append_metrics`**: A bare `except Exception: pass` swallows every error, including a bad path or a full disk. Metrics are lost without any signal. Let the error propagate, or handle it once at the loop level.
- **`delete_checkpoint`**: It raises `FileNotFoundError` when the file is absent. The natural definition is "ensure absent". Also, the "keep only the latest checkpoint" policy lives in `cli.run_example`, but it is a storage concern. The same `storage` module also builds the checkpoint paths, so the file layout is spread across `RunDirectory`, `save_checkpoint` and `delete_checkpoint`.

## `minitrain/cli.py`

- **`run_example`**: It is a shallow orchestrator with many problems.
  - It leaks knowledge: standardization wiring, the checkpoint-rotation policy, and a split fraction, batch size, seed and patience that are all hardcoded.
  - `epochs` and `lr` are exposed, but the optimizer name (always `"momentum"`) is not.
  - It calls `fit_model(..., 1, ...)[-1]` once per epoch to get a one-epoch loop.
  - It prints inside what is documented as a function that returns metrics.
  - It returns the anonymous tuple from `compute_metrics`.
  - It writes `val_mse` but not `val_mae` to the metrics file, while the sink gets both. The two records disagree.
- **`LoggingSink`**: It is the only implementation of the `sink.record` interface, so the seam is hypothetical today. It is cheap, though, so I'd leave it.
- **`main`**: It forwards `--task` and `--epochs` positionally into `run_example`. Positional forwarding of six arguments is easy to get wrong. This is minor.

## Priority
The most consequential problems are `RunDirectory.__init__` (data loss), `append_metrics` (silent failure), `batch_errors` (a task-specific branch in shared code, threaded through four layers), and `FeatureStats`/`FeatureTransform` (a split that exposes shared knowledge to the caller).

**Confidence:** the problems above are all things I read directly in the code. The empty-validation-set crash follows from the arithmetic and I haven't run it. Which of these matter is your call. I judged them against the design vocabulary in the codebase-design skill, not against your requirements.