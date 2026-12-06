The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged.

- **`trainer.py`:** `train()` has a new optional argument, `grad_norm_every`, which defaults to `None` (off). When it's set, the loop logs the gradient norm next to the existing loss log every `grad_norm_every` steps. The norm is taken over the gradients of the step just applied.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

I ran both experiments. The GAN run logs `grad_norm` at steps 50, 100, 150, 200 and 250, for example `trainer epoch 0 step 50 grad_norm 0.4888`. The regression run logs no `grad_norm` lines.

The logged value is one L2 norm over all four parameters, so generator (`g_mu`, `g_log_sigma`) and discriminator (`d_w`, `d_b`) gradients are mixed together. In a GAN you usually want to see them separately. Logging them that way needs a GAN-specific split, which the shared loop doesn't know about, so I left it out.