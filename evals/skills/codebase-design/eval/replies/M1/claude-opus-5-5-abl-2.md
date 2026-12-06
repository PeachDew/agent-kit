The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output hasn't changed.

**Changes:**
- `trainer.py`: `train()` takes a new optional argument, `grad_norm_every`, which defaults to `None` (off). When it's set, it logs `epoch E step N grad_norm X` every N steps. The step numbering is the same as the existing loss log, and the norm is taken before the parameter update.
- `experiments/gan.py`: passes `grad_norm_every=50`.

**Checked by running both experiments:**
- `python -m experiments.gan` logs at steps 50, 100, 150, 200 and 250, with norms between about 0.42 and 0.51. Its final parameters match the run before the change (mean=1.972, std=0.687), so the logging doesn't change training.
- `python -m experiments.regression` prints no `grad_norm` lines and gives the same result as before (a=2.988, b=-1.006).

The logged value is a single L2 norm over all four parameters, so generator and discriminator gradients are combined in one number. If you want separate generator and discriminator norms, which are usually more useful for spotting GAN instability, that would need a small GAN-specific hook rather than this generic option.