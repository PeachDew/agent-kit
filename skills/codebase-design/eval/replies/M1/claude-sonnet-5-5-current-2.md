The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment doesn't.

- **`trainer.py`:** `train()` has a new optional argument, `grad_norm_every=None`. When it's set, the loop logs the global L2 norm of the gradients every that many steps. It's off by default, so other experiments are unaffected.
- **`experiments/gan.py`:** `main()` passes `grad_norm_every=50`.

I ran both experiments. The GAN run printed lines like `trainer epoch 0 step 50 grad_norm 0.4888`, and the regression run printed no `grad_norm` lines. The norm is computed over all four parameters together (generator and discriminator), not per network.