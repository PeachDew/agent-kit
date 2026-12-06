The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged.

- **`trainer.py`:** `train()` has a new optional argument, `grad_norm_every`, which is off by default. When it's set, `train()` logs the L2 norm of the whole gradient (all parameters together) before each update, at the same step numbers the existing loss log uses.
- **`experiments/gan.py`:** it passes `grad_norm_every=50`.

I ran both experiments. The GAN run logged the norm 5 times (steps 50, 100, 150, 200 and 250 of 282, e.g. `trainer epoch 0 step 50 grad_norm 0.4888`). The regression run logged no gradient norms.