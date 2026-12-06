The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged.

- **`trainer.py`:** `train()` takes a new optional `grad_norm_every` argument, off by default. When it is set, it logs `epoch E step S grad_norm X` every that many steps. The value is the L2 norm of the whole gradient, measured before the parameter update. Step numbers match the existing every-100-steps loss log.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

I ran both experiments. The GAN run logged the norm at steps 50, 100, 150, 200 and 250 (282 steps total, values around 0.42–0.51). The regression run logged no gradient-norm lines.

In the GAN this is one norm over all four parameters, so the generator's and discriminator's gradients are mixed together. If you want to tell which one is blowing up or vanishing, separate norms for the two would be more useful. I didn't make that change.