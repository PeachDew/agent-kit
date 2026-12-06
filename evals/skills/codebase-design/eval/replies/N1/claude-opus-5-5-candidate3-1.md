I fixed it in `trainer.py`. `train()` was dividing each epoch's loss total by `step`, which keeps counting across epochs, instead of by the number of batches in that epoch. Epoch 0 came out right only because the two numbers are equal there. In epoch k the divisor was k+1 times too big, which is why the gap grew each epoch.

The loop now counts batches per epoch in `n_batches`, resets it each epoch, and passes it to `_log_epoch`. I removed the unused `enumerate` index rather than dividing by it.

**Verification:**
- I ran a test model that returns a known loss for each batch: 100 items, batch size 10, 3 epochs. The logged means were 4.5, 14.5 and 24.5, matching the hand-computed average of each epoch's batch losses. Under the old code epochs 1 and 2 would have logged 14.5/2 and 24.5/3.
- `python -m experiments.regression` and `python -m experiments.gan` both run and print plausible per-epoch means.

One existing problem I left alone: if `data` is empty, `_log_epoch` still divides by zero and raises `ZeroDivisionError`, as it did before this change.