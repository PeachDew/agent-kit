The GAN experiment now logs the gradient norm every 50 steps. I ran both experiments to check. The GAN printed 5 `grad_norm` lines over its 282 steps (steps 50 to 250), and regression printed none.

- **`trainer.py`:** `train` has a new `grad_norm_every=None` argument. When it is a positive int, `train` logs the L2 norm of all gradients at INFO every that many steps. I documented the argument in the docstring.
- **`experiments/gan.py`:** `main` passes `grad_norm_every=50`.

I did it this way because the shared loop shouldn't branch on an experiment name. The logging is a default-off option, and only the GAN turns it on. Any other experiment can opt in the same way.

The GAN run ends at generator mean 1.972 and std 0.687, well short of the data's 4.0 and 1.25. That's how the code behaved before my change too, since I only added logging. I didn't look into why.