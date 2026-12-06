The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged. I ran both to check: the GAN printed a `grad_norm` line at steps 50, 100, 150, 200 and 250 (282 steps in total), and the regression printed none.

**What changed:**
- `trainer.py`: `train()` takes a new optional argument, `grad_norm_every`, which is off by default. When it is set, `train()` logs the L2 norm of the gradient over all parameters, taken before the update, using the same `trainer` logger and the same step numbers as the existing loss line. For example: `trainer epoch 0 step 50 grad_norm 0.4888`.
- `experiments/gan.py`: passes `grad_norm_every=50`.

I didn't put a check like "if this is the GAN" inside the shared training loop, because that would put one experiment's special case in shared code. The GAN switches the logging on itself, and the norm calculation stays in the trainer, which is where the gradients are.

The norm is the combined norm of the generator and discriminator gradients. If you want them logged separately, that would have to go in `TinyGAN`, because only the GAN code knows which parameters belong to which network.