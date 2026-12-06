The gan experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged.

- **`trainer.py`:** `train()` takes a new optional argument, `grad_norm_every`, which defaults to `None` (no logging). When it's set, the loop logs the L2 norm of all parameter gradients combined, measured before that step's update, every that many steps.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

I ran both experiments. The gan run logged `grad_norm` at steps 50, 100, 150, 200 and 250 (the first was `epoch 0 step 50 grad_norm 0.4888`). The regression run logged no `grad_norm` lines.

The norm covers the discriminator and generator gradients together. If you want each one's norm logged separately, that needs a small gan-specific change.