Here is what I found.

| # | Name | Problem |
|---|---|---|
| 1 | `fit_model` (train.py) | Pass-through to `train_epochs`; `run_example` could call `train_epochs` directly. |
| 2 | `RunDirectory.__init__` | Deletes the directory with no warning. |
| 3 | `storage.append_metrics` | Swallows all exceptions. |
| 4 | `data.make_batches` | `num_examples` duplicates `len(examples)`. |

### Checked, no problem

| Name | Verdict |
|---|---|
| `make_optimizer` | Fine: real dispatcher. |
| `predict_row` | Fine, the raise is needed. |

**Also worth noting**

- `LossTracker`: but only minor, the `started` flag could go.
- `cosine_schedule` is fine.
