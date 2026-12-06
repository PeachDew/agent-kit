The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged.

- **`trainer.py`:** `train()` takes a new optional argument, `grad_norm_every`, which defaults to `None` (off). When it is set, the trainer logs the L2 norm of the whole gradient (all parameters together) every N steps. It measures the gradient before the update, and uses the same step numbering as the existing loss line.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

I ran both experiments. The GAN run logged `grad_norm` at steps 50, 100, 150, 200 and 250 (for example `trainer epoch 0 step 50 grad_norm 0.4888`), and its final result matched the run without this change. The regression run logged no `grad_norm` lines.

The GAN's generator and discriminator gradients are combined into one norm. If you want them logged separately, the trainer would need to know which parameters belong to which network.