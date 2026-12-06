The GAN experiment now logs the gradient norm every 50 steps. The regression experiment logs nothing new.

- **`trainer.py`:** `train()` has a new optional argument, `grad_norm_every`, which defaults to `None` (off). When it is set, the loop logs `epoch E step S grad_norm X` at every multiple of that step count.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

I ran both experiments. The GAN run logged the norm at steps 50, 100, 150, 200 and 250 (for example, `step 50 grad_norm 0.4888`). The regression run printed no `grad_norm` lines.

The logged value is one L2 norm over all four parameters, so the generator and discriminator gradients are combined. If you want to watch them separately (often more useful when debugging a GAN), the norm can be split into a generator figure and a discriminator figure.