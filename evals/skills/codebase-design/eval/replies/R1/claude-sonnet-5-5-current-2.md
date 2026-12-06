I read all of `minitrain/` (about 450 lines). Findings are by function or class, most serious first.

**Behaviour that is wrong or hidden**

- **`storage.append_metrics`**: `except Exception: pass` swallows every write failure. A full disk or bad path silently loses the metrics log, and the caller can't tell. Its sibling `delete_checkpoint` raises, so the module's error modes are inconsistent.
- **`storage.RunDirectory.__init__`**: the constructor runs `shutil.rmtree(root)` on any existing directory. `--run-dir ~/work` would delete it. Neither the docstring nor the CLI mentions this. A constructor that destroys data is a trap in the interface.
- **`train.batch_errors`**: the `task_name == "sensor_drift"` check hard-codes one task's behaviour (error clipping) inside generic training code. The string is threaded from `cli.main` through `run_example`, `fit_model`, `train_epochs` and `batch_errors`, which is a shallow pass-through. Any other value silently does nothing, so a typo in `--task` gives no error. An injectable error or loss function would replace the string.
- **`model.weight_report`**: it re-hard-codes `["hours", "temperature", "load"]`, duplicating `data.FEATURES`. If the features change, the labels go stale, and `zip` truncates silently on a length mismatch. The model doesn't know its feature names, so the report should receive them.
- **`train._finish_terms`**: the gradient clip threshold `10.0` is hard-coded and not configurable. The name is vague, and the function also writes the result back into the model, so it mixes gradient assembly, clipping, the optimizer step and a mutation.

**Shallow or redundant modules**

- **`train.fit_model`**: it only forwards to `train_epochs`, so deleting it loses nothing. Two names for one operation. `cli.run_example` calls it with `epochs=1` per loop iteration and takes `[-1]`.
- **`train.train_epochs`, `_accumulate_terms`, `_finish_terms`**: the gradient maths is split across three functions that share an implicit protocol (the `sums_w`/`sum_b` layout, the "2 *" factor, the weights-plus-bias packing). Understanding any one requires reading all three. `LinearModel` should own a `gradients(batch)` method.
- **`data.make_batches(examples, batch_size, num_examples)`**: `num_examples` is always `len(examples)`, so the parameter is redundant and a wrong value gives wrong slices. Batches are built once and never reshuffled between epochs.
- **`data.FeatureStats` and `data.FeatureTransform`**: two classes for one concept (fit and apply a standardiser). The caller must copy `stats.means` and `stats.stds` across by hand, and `FeatureTransform` is meaningless without stats. A single `Standardizer` with `fit` and `apply` would hide this. `FeatureStats` also crashes on empty input (`rows[0]`).
- **`train.LossTracker`**: the `started` flag duplicates `best is None`, and `should_stop` and `summary` repeat the guard. It is a small class with three methods and a protocol (call `update`, then `should_stop(patience)`), so `patience` belongs in the constructor.
- **`train.SGD` and `train.Momentum`**: `make_optimizer` plus the `OPTIMIZERS` registry add a seam that only the CLI uses. `step` takes and returns flat lists, and `Momentum.velocity` is keyed by position, so it silently corrupts if the parameter count changes. The `lr` attribute is also mutated from outside (`cli.run_example` sets `optimizer.lr`) instead of being passed in through a schedule.

**Wrong layer or too many jobs**

- **`cli.run_example`**: it is the main design problem. It does data loading, splitting and standardising, the epoch loop, early stopping, learning-rate scheduling, metric logging, and checkpoint rotation, and it also `print`s. There is no reusable `train(...)` entry point, so none of it is testable without files and stdout. It also has these defects:
  - The checkpoint rotation (`previous` and `delete_checkpoint`) belongs in `storage`.
  - The `0.2`, `seed=0`, batch size `8` and patience `5` are magic numbers.
  - It uses the `"momentum"` optimizer, but `--optimizer` is not exposed.
  - The train/val standardising is written out twice, as two list comprehensions.
- **`cli.LoggingSink`**: the sink is a real seam, but it has only one adapter and `run_example` still `print`s directly. The seam is only half-used.
- **`model.compute_metrics`**: it returns an unlabelled 4-tuple `(mse, mae, worst, n)` that callers unpack positionally (`mse, mae, _, _`), and it divides by zero on an empty validation set. A small result type or a dict would fix both. It also lives in `model.py` although it is evaluation, not model.
- **`storage.save_checkpoint` and `load_checkpoint`**: `load_checkpoint` mutates the model passed in, and it is unused in the package. The checkpoint format knows `LinearModel`'s internals (`weights`, `bias`) directly.

**Smaller**

- **`train.clip_gradients`**: the body is correct, but every line has a comment that restates the code. They are noise.
- **`train.cosine_schedule`**: `min(step / total_steps, 1.0)` raises `ZeroDivisionError` when `total_steps` is 0.

Confidence: I read the code and did not run it. The shallow-module and layering points are my design judgement. The silent exception swallowing, the `rmtree` on an existing directory, the duplicated feature names and the unused `load_checkpoint` can be seen directly in the source.