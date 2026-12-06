The GAN experiment now logs the gradient norm every 50 steps, and regression logs none.

- **`trainer.py`:** `train` takes a new optional `grad_norm_every` argument, off by default. When set, it logs the L2 norm of all gradients every that many steps.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

I ran both experiments with `python3`. The GAN printed lines like `trainer step 50 grad_norm 0.4888`, and regression printed zero `grad_norm` lines. I only looked at the first few lines of GAN output and didn't check the final summary line.

The norm covers the discriminator and generator parameters together, since `TinyGAN` returns a single grads dict. Separate norms per network would need a change to the model's interface.