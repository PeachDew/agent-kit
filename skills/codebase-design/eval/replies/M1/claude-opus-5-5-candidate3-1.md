The GAN experiment now logs the gradient norm every 50 steps. I ran both experiments: the GAN prints it at steps 50, 100, … 250 out of 282, and the regression output has no grad-norm lines.

How it works:
- `trainer.py` has a new optional argument, `grad_norm_every`, which defaults to `None` (off). When it's set, the trainer logs the L2 norm of the gradient across all parameters before applying the update, e.g. `epoch 1 step 150 grad_norm 0.4852`.
- `experiments/gan.py` passes `grad_norm_every=50`. `regression.py` doesn't pass it, so it behaves as before.

The norm combines generator and discriminator gradients into one number, because the GAN returns them as a single dict. If you'd rather see a separate norm for each network, the logging would need to live in `gan.py` instead.

I moved `step += 1` above the parameter update. The existing loss log still fires at the same steps (100, 200, 300) as before.