The GAN experiment now logs the gradient norm every 50 steps, and regression doesn't.

I ran both experiments to check. The GAN run printed lines like `trainer epoch 0 step 50 grad_norm 0.4888`, and the regression run printed no `grad_norm` lines. I didn't run any tests.

- **`trainer.py`:** `train()` takes a new optional `grad_norm_every=None` argument. When it's set, `train()` logs the L2 norm of all gradients together every that many steps. I made it opt-in because the training loop is shared by both experiments.
- **`experiments/gan.py`:** the call to `train()` passes `grad_norm_every=50`.

The norm is the combined norm over the generator and discriminator gradients, not one per network. If you want them logged separately, that would need a small change.