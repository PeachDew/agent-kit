The GAN experiment now logs the gradient norm every 50 steps, and regression doesn't. I ran both: `experiments.gan` printed 5 `grad_norm` lines and `experiments.regression` printed none.

- **`trainer.py`:** `train()` takes a new optional argument, `grad_norm_every`, which defaults to `None` (no logging). When it's set, `train()` logs the global L2 norm of all gradients at that interval, for example `trainer epoch 0 step 50 grad_norm 0.4888`.
- **`experiments/gan.py`:** `main()` passes `grad_norm_every=50`.

The norm is taken over all four parameters, the discriminator's and the generator's together. If you'd rather have separate norms for the generator and discriminator, that would be a small follow-up.