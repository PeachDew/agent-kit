The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment doesn't log it.

I ran both. The GAN run printed lines like `trainer epoch 0 step 50 grad_norm 0.4888`, and the regression run printed no `grad_norm` lines.

- **`trainer.py`:** `train()` takes a new optional `grad_norm_every` argument, which defaults to `None` (off). When it's set, `train()` logs the L2 norm of the gradients over all parameters at that interval. The training loop is shared, so this was the smallest way to add it without affecting regression.
- **`experiments/gan.py`:** the `train()` call passes `grad_norm_every=50`.

The norm is taken over the combined generator and discriminator gradients, because the GAN model returns them together. It is not reported separately for each network.