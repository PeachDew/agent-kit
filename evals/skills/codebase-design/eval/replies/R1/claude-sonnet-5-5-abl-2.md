I read all of `minitrain/` and did not run it. The problems are listed by function or class, most serious first.

**Correctness and safety risks**
- **`RunDirectory.__init__` (storage.py):** The constructor runs `shutil.rmtree` on `root` if it exists. `--run-dir ~/work` would wipe that directory without asking. A constructor that only builds paths should not do this. It is also a class that only joins paths, while the actual file operations are free functions.
- **`append_metrics` (storage.py):** `except Exception: pass` hides every write failure, such as a full disk, a bad path or a non-serializable value. The metrics file can end up silently incomplete.
- **`compute_metrics` (model.py):** It divides by `n` with no empty check. `train_val_split` uses `int(len * 0.2)`, so small datasets give an empty validation set and a `ZeroDivisionError`. It also returns a positional 4-tuple `(mse, mae, worst, n)`. `run_example` unpacks it as `mse, mae, _, _`, which breaks if the order changes. A named result (dataclass or dict) fits better.

**Domain logic in generic code**
- **`batch_errors` and the `task_name` parameter (train.py, cli.py):** The generic training path special-cases the string `"sensor_drift"`. That string is threaded through `run_example`, `fit_model`, `train_epochs` and the `--task` flag. Per-task behavior should be a passed-in loss or error function, not a magic string. The clipped errors also feed the reported loss, so the reported metric changes with the task.
- **`weight_report` (model.py):** It hardcodes `["hours", "temperature", "load"]`, which duplicates `data.FEATURES`. The model module should not know the dataset's columns. `zip` also silently truncates if the widths differ.

**Structure and responsibility**
- **`run_example` (cli.py):** One function does loading, splitting, normalizing, batching, the training loop, early stopping, the checkpoint rotation policy, metrics logging and printing. It lives in the CLI module, so it can't be reused without the CLI. It hardcodes the split fraction (0.2), the seed, the batch size (8), the optimizer (`"momentum"`) and the patience (5). It has seven positional or defaulted parameters. It prints as well as returning, and it ignores the `sink` abstraction for that output. It also recomputes `compute_metrics` at the end. Early stopping watches training loss even though validation metrics are available.
- **`fit_model` (train.py):** It only forwards to `train_epochs`, so it adds nothing. `run_example` calls it with `epochs=1` in a loop, which makes the `epochs` parameter and the `[-1]` indexing awkward.
- **`train_epochs`, `_accumulate_terms`, `_finish_terms` (train.py):**
  - The MSE gradient is hand-coded inside the training module, separate from the model that owns the parameters.
  - `_finish_terms` is vaguely named. It clips with a hardcoded `10.0`, flattens the parameters via `model.weights + [model.bias]`, runs the optimizer and writes the results back.
  - `history.append(total / len(batches))` fails on an empty batch list.
- **`FeatureStats` and `FeatureTransform` (data.py):** These are two classes for one fit/transform concept. The caller has to pull `.means` and `.stds` out of one and pass them to the other, as `run_example` does. Both take unvalidated input, so an empty `rows` raises `IndexError`.
- **`make_batches` (data.py):** `num_examples` is redundant with `len(examples)`. If the two disagree, you get silently wrong batches.
- **`data.FEATURES` and `TARGET`, and `load_examples` (data.py):** The schema is fixed at module level, so `load_examples` can only read this one dataset. `run_example` takes the model width from `len(data.FEATURES)`.

**Coupling and state**
- **`save_checkpoint` and `load_checkpoint` (storage.py):**
  - Storage reaches into `LinearModel` internals (`weights`, `bias`).
  - Optimizer state, meaning the momentum velocity, is not saved, so a resumed run would not match the original.
  - `load_checkpoint` mutates the model in place and is never used in this package.
  - The "keep only the latest checkpoint" policy lives in `run_example`, not in storage.
- **`delete_checkpoint` (storage.py):** It raises on a missing file, while the neighboring `append_metrics` swallows all errors. The error handling is inconsistent across the module.
- **`Optimizer.lr` handling (`SGD`, `Momentum`; `run_example`):** `run_example` overwrites `optimizer.lr` from outside on every epoch, so the schedule is not part of the optimizer or the trainer. `Momentum` keys its velocity by list index and takes flat parameter lists. `make_optimizer(name, lr)` cannot set `beta`.

**Minor**
- **`LossTracker` (train.py):** `started` duplicates what `best is None` already says. `patience` is passed on each `should_stop` call instead of being set once.
- **`clip_gradients` (train.py):** Every line has a comment that restates the code. This is a style problem, not a design one.

**Not a problem:** `train_val_split`, `cosine_schedule`, `LinearModel`, and `LoggingSink` are small and single-purpose.