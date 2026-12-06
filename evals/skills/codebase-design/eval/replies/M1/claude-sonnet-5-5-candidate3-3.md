The gan experiment now logs the gradient norm every 50 steps, and regression logs only its loss, as before. I ran both experiments to check.

- **`trainer.py`:** `train` takes a new optional `grad_norm_every` argument, off by default. When it's set, the loop logs the L2 norm of all gradients together at every Nth step.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

The gan run printed lines like `trainer epoch 0 step 50 grad_norm 0.4888`, from step 50 through step 250. The regression run printed no `grad_norm` lines.

The norm covers the generator and discriminator parameters together, because `TinyGAN` returns one combined gradient dict. If you want separate generator and discriminator norms, that needs a change inside the model.

I haven't committed anything.