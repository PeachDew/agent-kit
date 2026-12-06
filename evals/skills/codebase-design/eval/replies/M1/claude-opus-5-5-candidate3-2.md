The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged.

**The change:**
- `trainer.py`: `train()` has a new optional argument, `grad_norm_every`, which defaults to `None` (off). When it is set, the loop logs the L2 norm of the gradient across all params every N steps, before the update is applied.
- `experiments/gan.py`: passes `grad_norm_every=50`.

**Checked by running both experiments:**
- `python3 -m experiments.gan` logs `grad_norm` at steps 50, 100, 150, 200 and 250 (for example, `trainer epoch 0 step 50 grad_norm 0.4888`). The final result is the same as before: 282 steps, generator mean 1.972, std 0.687.
- `python3 -m experiments.regression` logs no `grad_norm` lines, and its final fit is unchanged (a=2.988, b=-1.006).

The number is one norm over the generator and discriminator gradients together, because that is how `loss_and_grads` returns them. If you want separate norms for the generator and the discriminator, that needs a small change in `gan.py`.