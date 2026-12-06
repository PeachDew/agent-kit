The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged.

- **`trainer.py`:** `train()` takes a new optional argument, `grad_norm_every`, which is off by default. When it's set, the loop logs the L2 norm of all the gradients together, measured before the update and numbered the same way as the existing loss lines.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

I ran both experiments. The GAN run took 282 steps and logged the norm 5 times (steps 50, 100, 150, 200 and 250), with values between 0.42 and 0.51. The regression run logged no norm lines.

The logged norm combines the generator and discriminator gradients into one number, because the model returns them in one dict. If you'd rather see a separate norm for each network, the GAN would need to say which parameter names belong to which network.