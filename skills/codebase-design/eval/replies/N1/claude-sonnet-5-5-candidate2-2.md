Fixed in `trainer.py`. `train()` divided each epoch's loss total by `step`, which counts batches across all epochs so far. From epoch 1 on, the denominator was too large, so the logged mean was too small.

It now counts the batches in the current epoch (`epoch_batches`) and divides by that.

I ran `train()` for 3 epochs on a stub model whose batch loss is always 1.0. Every epoch logged a mean of 1.0000, where the old code would have given 0.5 and 0.33 for epochs 1 and 2. I didn't run the experiments in `experiments/`.