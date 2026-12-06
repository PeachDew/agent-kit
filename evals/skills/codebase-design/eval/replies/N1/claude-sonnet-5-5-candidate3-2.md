Fixed in `trainer.py:40`. `train()` passed `step` to `_log_epoch` as the batch count. `step` counts batches across all epochs, but `epoch_total` is reset each epoch. From epoch 1 on, the divisor was too large, so the mean came out too small, and the gap grew with each epoch. It now passes `i`, the number of batches in the current epoch.

I checked it with a stub model that always returns loss 1.0, 40 samples, batch size 16 and 3 epochs. Every epoch now logs a mean of 1.0000, which is the true average. I didn't run the repo's own experiments.

If `data` is empty, `i` is never set, so `train()` would raise a `NameError`. The old code would have raised `ZeroDivisionError` for an empty first epoch, so it already failed on empty data. I left that alone.