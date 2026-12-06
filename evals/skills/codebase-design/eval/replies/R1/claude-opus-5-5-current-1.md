I read all five modules in `minitrain/` but didn't run anything. Every point below comes from reading the code. They're grouped by module, with the most serious problems first.

## storage.py

- **`RunDirectory`**: The docstring calls it "Paths for the files of one training run", but its constructor runs `shutil.rmtree(root)` on any existing directory (`storage.py:12-13`). So `--run-dir ~/results` silently wipes that directory. A class that only builds paths shouldn't delete anything. Deleting a directory should be an explicit, named operation, or the code should refuse a directory that isn't empty.
- **`append_metrics`**: `except Exception: pass` (`storage.py:54-55`) swallows every failure: wrong path, full disk, or a value that can't be turned into JSON. Metrics go missing and nothing reports it.
- **`delete_checkpoint`**: This is a pass-through. `os.remove` already raises `FileNotFoundError`, so the `exists` check adds nothing except a race between the check and the delete. Deleting the function loses no behaviour. The real behaviour, "keep only the latest checkpoint", lives in `run_example` (`cli.py:55-59`), when it belongs behind the storage interface (for example, a method on `RunDirectory`).
- **`save_checkpoint` / `load_checkpoint`**: Both reach into `model.weights` and `model.bias` directly, and `load_checkpoint` changes the model in place instead of returning its state. Any change to how `LinearModel` stores its parameters has to be made here as well (see `LinearModel`).

## train.py

- **`batch_errors`**: It branches on the string `task_name == "sensor_drift"` inside generic training code. To support that one special case, `task_name` is passed through `main` → `run_example` → `fit_model` → `train_epochs` → `batch_errors`. The clipping should be an explicit parameter, such as `error_clip=1.0` or a loss function passed in. Side effect: the "training loss" reported for that task is computed from the clipped errors, not the real ones.
- **`fit_model`**: This is a pure pass-through to `train_epochs`, with the same arguments, the same return value and a shorter docstring. Two names for one operation.
- **`train_epochs`**: It has an epoch loop, but the only caller (`run_example`) calls it with `epochs=1` inside its own epoch loop. So there are two epoch loops, and the one in `train.py` is never used for more than one pass.
- **`_accumulate_terms` / `_finish_terms`**: The names hide what they do: compute the MSE gradient, then average it, clip it, step the optimizer and write the result back into the model. The split falls in an odd place, with summing in one function and dividing by `n` in the other. `_finish_terms` also hard-codes the clip norm `10.0` (`train.py:138`), so callers can't change it. The gradient code also has to know the model's parameter layout (`weights + [bias]`).
- **`SGD` / `Momentum` / `make_optimizer`**: Callers change the learning rate by assigning `optimizer.lr` from outside (`cli.py:48`), so the schedule is applied by reaching into the optimizer's state. `make_optimizer` only forwards `lr`, so `beta` can't be set. The name-based registry is unused flexibility: the CLI hard-codes `"momentum"` and has no flag to choose an optimizer.
- **`LossTracker`**: `patience` is passed on every `should_stop` call when it belongs in the constructor, so a caller could pass different values on different calls. `started` repeats what `best is None` already says. Its only caller feeds it the training loss rather than the validation loss, so early stopping is driven by training loss (a usage problem in `run_example`).
- **`clip_gradients`**: The design is fine, but the comments restate each line ("take the square root of the total") and add nothing.

## data.py

- **`FeatureStats` / `FeatureTransform`**: One concept, standardisation, is split into two shallow classes. The caller has to connect them by hand (`FeatureTransform(stats.means, stats.stds)`). `apply` takes bare feature rows, not `(features, target)` examples, so the caller has to split the pairs and zip them back together twice (`cli.py:35-38`). A single standardiser with `fit` and `transform` methods that work on examples would remove all of that from callers.
- **`make_batches`**: `num_examples` repeats `len(examples)`, and passing a different value goes wrong. Too small silently drops data. Too large produces empty batches, and `train_epochs` then divides by `len(errors) == 0`. Batches are also built once and never reshuffled between epochs.
- **`FEATURES` / `TARGET` (with `load_examples`)**: The schema is a module constant, so `load_examples` can only read this one CSV layout. The CLI promises "tabular CSV data" in general.

## model.py

- **`weight_report`**: It hard-codes `["hours", "temperature", "load"]` instead of using `data.FEATURES`. If the features change, the report labels weights wrongly and raises no error.
- **`compute_metrics`**: It returns a 4-tuple that callers have to unpack by position (`mse, mae, _, _` at `cli.py:51`). Adding or reordering a metric breaks every caller silently. It should return a named structure or a dict, especially since `run_example` already builds a dict from it for the sink.
- **`LinearModel`**: `weights` and `bias` are public and get changed from outside by `train._finish_terms` and `storage.load_checkpoint`. The parameter layout (`weights + [bias]`) is known in three modules, not one.

## cli.py

- **`run_example`**: This is the main problem in the package. It does data loading, splitting, standardisation, batching, building the optimizer, the epoch loop, the LR schedule, early stopping, checkpoint rotation, metrics logging and printing. Batch size `8`, validation fraction `0.2`, seed `0`, optimizer `"momentum"` and patience `5` are all buried inside it. It also:
  - has two output channels: it takes a `sink` for metrics, then `print`s the weight report and summary straight to stdout, and also writes metrics to a file through `append_metrics` with a different set of keys. The metrics file could be a second sink adapter.
  - creates its own `RunDirectory`, so calling it runs the `rmtree` side effect described above.
  - calls `compute_metrics` again at the end on a model it has already evaluated.
  - has a misleading name: it runs a full training job, not "an example".

`LoggingSink` and `main` have no real problems. The sink is a real seam: it's passed in, and a test can supply a second adapter.

**What I'd fix first:** the `rmtree` in `RunDirectory` and the silent `except` in `append_metrics` can lose data or hide failures. After those, take the `task_name`/`batch_errors` special case out of the training path, then split `run_example` so the pipeline's settings are visible to callers instead of buried in the function.