Fixed in `trainer.py`. `train()` was dividing each epoch's loss total by `step`, which keeps counting across epochs, so the divisor grew each epoch and the mean shrank. It now divides by a per-epoch batch counter.

I checked it with a stub model that always returns loss 2.0, over 3 epochs of 3 batches each. Every epoch now logs a mean of 2.0000. I didn't run it against the real experiments.