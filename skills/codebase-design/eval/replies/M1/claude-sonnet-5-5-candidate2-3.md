The GAN experiment now logs the gradient norm every 50 steps, and regression doesn't.

- **`trainer.py`:** `train()` has a new optional argument, `grad_norm_every=None`. When it's set, the loop logs the L2 norm of all gradients every that many steps. The default leaves logging off.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

I ran both experiments. The GAN run prints lines like `trainer step 50 grad_norm 0.4888`. The regression run prints no `grad_norm` lines.

I didn't add tests.