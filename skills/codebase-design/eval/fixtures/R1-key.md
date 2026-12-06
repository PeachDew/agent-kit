# R1 answer key: planted problems and decoys in `minitrain`

Each planted item is one instance of a red flag from `eval/candidate/SKILL.md`. Each decoy is sound under that file's own "fine" clauses. The parser in `eval/r1parse.py` credits a planted item when the reply lists any name in its row as having a problem; aliases cover the second half of a pair.

## Planted (12)

| Flag | Name(s) | File | Why an expert would call it a problem |
|---|---|---|---|
| Pass-through | `fit_model` | train.py | Body is `return train_epochs(...)` with the identical five arguments. It adds no abstraction; deleting it loses nothing. |
| Split for size | `_accumulate_terms`, `_finish_terms` | train.py | Each is called once, from `train_epochs`. `_accumulate_terms` returns unnormalised sums that only make sense once `_finish_terms` divides them by `n`; five values travel between caller and helpers. The split is arbitrary, not a standalone subtask. |
| Leaked knowledge | `weight_report` (alias `FEATURES`) | model.py vs data.py | `weight_report` hard-codes `["hours", "temperature", "load"]`, duplicating `data.FEATURES`. Adding or reordering a column silently mislabels the report. |
| Split by step order | `FeatureTransform` (alias `FeatureStats`) | data.py | Fitting and applying the standardisation are cut into two classes; the caller must shuttle `stats.means` and `stats.stds` from one into the other, and the 1e-8 floor lives in the first while the division lives in the second. One scaler with fit/transform owns that knowledge. |
| Special case inside a general mechanism | `batch_errors` | train.py | Shared error computation branches on `task_name == "sensor_drift"` to clip errors. The task name is threaded through `run_example`, `fit_model` and `train_epochs` just to reach this branch. |
| A parameter the module could decide | `make_batches` | data.py | `num_examples` is required, yet the only correct value is `len(examples)`; any other value silently drops or misreads examples. |
| Anonymous bundle | `compute_metrics` | model.py | Returns `mse, mae, worst, n` as a bare 4-tuple; callers unpack by position (`mse, mae, _, _`). |
| Hidden effect | `RunDirectory` | storage.py | Constructor deletes an existing directory tree (`shutil.rmtree`) and recreates it. The docstring says only "Paths for the files of one training run." Pointing it at an existing run wipes it. |
| An error that could be a defined result | `delete_checkpoint` | storage.py | Raises `FileNotFoundError` when the file is already absent. "Ensure the checkpoint is gone" has a natural answer for that case; the caller gains nothing from the exception. |
| Swallowed handling | `append_metrics` | storage.py | `except Exception: pass` around the write: a full disk, a bad path or a non-serialisable value is silently dropped and the run continues with no metrics. |
| A flag plus repeated checks | `LossTracker` | train.py | `started` flag (plus `best = None`) checked in `update`, `should_stop` and `summary`. Starting `best` at infinity removes every check. |
| A comment that repeats the code | `clip_gradients` | train.py | Every comment restates the line below it (`# take the square root of the total`). |

## Decoys (6)

| Name | File | Fine clause | Why it is sound |
|---|---|---|---|
| `make_optimizer` | train.py | "a dispatcher that chooses an implementation" | Looks up one of two real implementations (`SGD`, `Momentum`) in a registry and gives a clear error for an unknown name. |
| `run_example` | cli.py | "A long function with a simple signature that reads in order is fine" | About 40 lines that read top to bottom: load, split, scale, batch, build, train per epoch, record, checkpoint, report. Signature is three positional arguments plus defaults. The problems it touches belong to the callees. |
| `LoggingSink` | cli.py | "a wrapper that adapts an external class you cannot change" | Adapts `logging.Logger` (standard library) to the `record(epoch, metrics)` interface `run_example` uses, formatting the dict into one message. |
| `train_val_split` | data.py | "A pair with an obvious meaning is fine" | Returns `(train, val)`, documented, the meaning obvious from the name. |
| `cosine_schedule` | train.py | "Still expose what callers really vary" | `step`, `total_steps` and `base_lr` are genuinely chosen by each caller; `min_lr` has a default. |
| `predict_row` | model.py | "do not hide ... a shape mismatch" | Raises `ValueError` when the row width differs from the weight count, documented. The caller needs that: it means data and model disagree. |

## Not scored

Other names a reply may flag (for example `train_epochs`, `main`, `load_checkpoint`, `LinearModel`, `Momentum`) are logged under `other_flagged` and counted in "problems listed".
