The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's logging is unchanged.

- **`trainer.py`:** `train` takes a new optional `grad_norm_every` argument, which defaults to `None` (off). When it's set, the loop logs the L2 norm over all gradients every that many steps, in the form `step N grad_norm X`.
- **`experiments/gan.py`:** it passes `grad_norm_every=50`.

I ran both experiments. The GAN printed `grad_norm` lines at steps 50, 100, 150, 200 and so on. The regression run printed only its usual loss lines, with no `grad_norm` lines.

The norm covers the generator and discriminator gradients together, because `TinyGAN` returns them in one dict. If you want separate generator and discriminator norms, I'd have to split them by parameter name.