I fixed the epoch mean loss in `trainer.py`. The per-epoch log now matches the average of that epoch's batch losses.

**Cause:** `train()` divided each epoch's total loss by `step`, which counts batches across all epochs. After epoch 0 the divisor was too large, so the mean came out too small, and the gap grew each epoch.

**Fix:** I added an `n_batches` counter that resets at the start of each epoch. `_log_epoch` now divides by that. I also removed the unused `enumerate` index.

**Check:** I ran a stub model that always returns a loss of 2.0, with 40 samples, batch size 16 and 3 epochs. Each epoch logged a mean of 2.0000. I didn't run the experiments in `experiments/`.