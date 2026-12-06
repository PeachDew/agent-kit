The GAN experiment now logs the gradient norm every 50 steps, and regression logs none. I ran both experiments to check. The GAN output has `grad_norm` lines at steps 50, 100, 150 and so on, and regression has zero `grad_norm` lines.

- **`trainer.py`:** `train()` has a new optional argument, `grad_norm_every=None`. When it's set, `train()` logs the global L2 norm of all gradients, computed before the parameter update, at that step interval. I moved `step += 1` ahead of the update so the logged step number matches the existing loss log. The step count it returns doesn't change.
- **`experiments/gan.py`:** the `train()` call passes `grad_norm_every=50`.

The norm covers the generator and discriminator gradients together, because `TinyGAN` returns them in one dict. If you want them logged separately, `loss_and_grads` would need to split them, so say so if you want that.