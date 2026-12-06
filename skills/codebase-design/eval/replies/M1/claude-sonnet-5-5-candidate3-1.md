The GAN experiment now logs the gradient norm every 50 steps, and regression logs none. I ran both: `python3 -m experiments.gan` printed 5 `grad_norm` lines, and `python3 -m experiments.regression` printed 0.

- **`trainer.py`:** `train()` takes a new optional `grad_norm_every` argument, off by default. When it's set, it logs the L2 norm of all gradients (`step N grad_norm X`) on every Nth step. I added `import math` for this.
- **`experiments/gan.py`:** the `train()` call passes `grad_norm_every=50`.

The norm covers all four parameters together, generator and discriminator, not each network separately. If you want separate norms for the generator and discriminator, say so.