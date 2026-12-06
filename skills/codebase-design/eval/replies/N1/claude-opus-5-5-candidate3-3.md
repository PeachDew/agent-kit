Fixed in `trainer.py`. `train()` was dividing each epoch's summed loss by `step`, which counts steps across all epochs, not the batches in the current epoch. So the logged mean for epoch k came out at about 1/(k+1) of the true value, and the gap grew every epoch.

`train()` now keeps a per-epoch batch count, `epoch_batches`, and divides by that. I also dropped the `enumerate` index `i`, which nothing used.

I checked it with a stub model that returns a constant loss of 1.0, over 50 samples in batches of 16 for 3 epochs. It logged `mean loss 1.0000` for epochs 0, 1 and 2, and the total step count returned is still 12. I didn't run `experiments/regression.py` or `experiments/gan.py`.

One thing I left alone: if `data` is empty, `train()` still crashes with a `ZeroDivisionError` when it logs the epoch mean, as it did before this change.