I read all of `minitrain/` and checked it against the deep-module criteria (leverage at the interface, deletion test, real seams). I didn't run anything. Everything below comes from reading the code.

## Design problems

**`train.fit_model`**
- It is a one-line pass-through to `train_epochs`.
- Deleting it removes no complexity, so it fails the deletion test.
- It makes callers learn two names for one operation.

**`train.batch_errors` and the `task_name` parameter**
- A dataset-specific rule (`"sensor_drift"` clips errors) is hard-coded inside a generic loss function.
- `task_name` is threaded through `cli.main`, `run_example`, `fit_model`, `train_epochs` and `batch_errors` just to reach that one `if`.
- Every layer's interface carries a string that only one function reads.
- Pass the error transform in as a dependency instead.

**`train._accumulate_terms` and `train._finish_terms`**
- They are one gradient step split into two helpers with vague names.
- The model's gradient lives in the training loop, not in `LinearModel`.
- `_finish_terms` reaches into `model.weights` and `model.bias`, concatenates them, and reassigns them.
- It also hard-codes `10.0` as the clip norm, which callers can't change.
- `LinearModel` has no behaviour of its own beyond `predict_row`. Giving it a `gradients` method and a `set_params` method would put the model's parameter knowledge in one place.

**`train.clip_gradients`**
- Its behaviour is fine.
- Nearly every line has a comment that restates the code ("compute the sum of squares").
- These comments should be removed.

**`train.LossTracker`**
- The `started` flag duplicates what `best is None` already says.
- `should_stop(patience)` takes patience per call instead of at construction.
- Its only caller feeds it training loss. Early stopping on training loss rarely triggers, because that loss keeps falling. This is my inference about intent, but the validation metrics are right there in `run_example`.

**`train` module as a whole**
- It holds optimizers, a registry, a schedule, gradient clipping, loss tracking and the training loop.
- These change for different reasons, so the module has no single purpose.

**`train.OPTIMIZERS` and `make_optimizer`**
- The registry is a seam with only one adapter in use. `"momentum"` is the only name ever passed, and `SGD` is never used.
- Treat this as a hypothetical seam.

**`cli.run_example`**
- It does too much:
  - data loading and splitting
  - standardisation
  - the epoch loop
  - learning-rate scheduling
  - metric logging
  - checkpoint rotation (save new, delete previous)
  - printing
  - the final evaluation
- Hard-coded `0.2`, `seed=0`, batch size `8`, `"momentum"` and `patience=5` can't be changed through the interface.
- It writes to stdout with `print`, even though it already takes a `sink`.
- It calls `compute_metrics` a second time on return when the last epoch's result was already computed.
- It sets `optimizer.lr` from outside, so the optimizer's internals leak into the caller.
- It is also in `cli.py` while `main` is the only real CLI code, so the pipeline can't be reused without importing the CLI.

**`cli.LoggingSink`**
- This is a minor point. It is the only adapter for `sink`, so the seam is hypothetical until a second one exists.
- It is harmless but doesn't yet earn its keep.

**`data.FeatureStats` and `data.FeatureTransform`**
- They are always used together and are split into two shallow classes.
- `run_example` has to copy `stats.means` and `stats.stds` from one into the other.
- A single `Standardizer` with `fit` and `transform` would hide this.
- `FeatureStats` also crashes on empty input (`rows[0]`).

**`data.make_batches`**
- `num_examples` is redundant with `len(examples)`.
- The caller can pass a mismatching value and silently get wrong batches.

**`data.FEATURES` and `data.TARGET`, with `load_examples`**
- The schema is a module-level constant, so the package can only read one dataset layout.
- `model.weight_report` copies the same names into its own `names` list. The two lists will drift apart when `FEATURES` changes.

**`model.compute_metrics`**
- It returns a bare 4-tuple `(mse, mae, worst, n)` that callers must unpack in the right order. `cli` does, in two places.
- It divides by zero when `examples` is empty. That can happen with a small CSV, since `int(len * 0.2)` rounds down to 0.
- A named result type would fix the first problem.

**`model.weight_report`**
- It is a presentation function that sits in the model module and holds its own copy of the feature names (see the entry on `data.FEATURES` above).

**`storage.RunDirectory.__init__`**
- The constructor deletes the directory if it already exists, using `shutil.rmtree`.
- With `--run-dir` pointing at an existing directory, the CLI silently destroys its contents.
- This is the most dangerous item on the list. A constructor should not do this, and the name gives no warning.

**`storage.RunDirectory`, `save_checkpoint` and `delete_checkpoint`**
- `RunDirectory` only builds paths, while the file operations are free functions that take those paths.
- Checkpoint rotation ("keep only the latest") is therefore left to the caller. It is a policy that belongs behind this interface.

**`storage.append_metrics`**
- `except Exception: pass` swallows every error, including a bad path, a full disk and unserialisable metrics.
- A training run can lose all its metrics and report nothing.

**`storage.load_checkpoint`**
- It mutates the model passed in and also returns the step, so it has two outputs of different kinds.
- Nothing calls it, so resuming is untested and unused.

## Not flagged
`LinearModel`, `train_val_split`, `load_examples`, `cosine_schedule`, `SGD` and `Momentum` look sound as written. `Momentum` keys its velocity by parameter index, which works but is fragile if parameter order changes.

## Priority
Fix the `RunDirectory` data-loss constructor first, then the swallowed exceptions in `append_metrics`. After those, the `task_name` threading and the split gradient logic in `train.py` give the largest structural payoff.