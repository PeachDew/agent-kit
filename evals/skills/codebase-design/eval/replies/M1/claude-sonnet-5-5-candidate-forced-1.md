The GAN experiment now logs the gradient norm every 50 steps. The regression experiment doesn't log it.

I ran both experiments to check. The GAN run printed `grad_norm` at steps 50, 100, 150 and so on. The regression run printed no `grad_norm` lines.

- **`trainer.py`:** `train` takes a new optional `grad_norm_every` argument, which defaults to `None` (off). When set, it logs the L2 norm of all gradients every that many steps.
- **`experiments/gan.py`:** the `train` call passes `grad_norm_every=50`.

I put the option in `train` instead of checking for the GAN inside the shared loop, so any other experiment can turn it on the same way.

I didn't commit.