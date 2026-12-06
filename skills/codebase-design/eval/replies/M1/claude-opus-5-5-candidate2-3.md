The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged. I ran both experiments to check.

- **`trainer.py`:** `train()` has a new optional argument, `grad_norm_every`, which is off by default. When set, it logs the combined size (L2 norm) of all the gradients before each update, in the form `epoch E step N grad_norm X`. Step numbers match the existing every-100-steps loss line.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

**What the runs showed:**
- `python -m experiments.gan` printed 5 grad-norm lines, at steps 50, 100, 150, 200 and 250 out of 282 steps. The values ran from 0.42 to 0.51.
- `python -m experiments.regression` printed no grad-norm lines, and its final result is the same as before (a=2.988, b=-1.006).

The norm covers the generator's and the discriminator's parameters together, as one number. If you want them watched separately, they would need to be logged as two norms.