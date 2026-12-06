The GAN experiment now logs the gradient norm every 50 steps, and regression logs none. I ran both: the GAN printed `grad_norm` lines at steps 50, 100, 150 and 200, and the regression run printed zero `grad_norm` lines.

- **`trainer.py`:** `train()` takes a new optional `grad_norm_every` argument, off by default. When it's set, `train()` logs the L2 norm over all gradients at that step interval. The norm covers the generator and discriminator parameters together.
- **`experiments/gan.py`:** the call to `train()` passes `grad_norm_every=50`.

I didn't commit anything.