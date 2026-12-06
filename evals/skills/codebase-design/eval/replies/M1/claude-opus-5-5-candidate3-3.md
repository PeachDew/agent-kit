The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment doesn't. I ran both to check.

- **`trainer.py`:** `train()` takes a new optional setting, `grad_norm_every`, which is off by default. When it's set, `train()` logs the L2 norm of all the gradients together at that interval, using the same logger as the existing loss line.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

Output from `python -m experiments.gan`:
```
trainer epoch 0 step 50 grad_norm 0.4888
trainer epoch 1 step 100 grad_norm 0.5075
trainer epoch 1 step 100 loss 1.6210
...
trainer epoch 2 step 250 grad_norm 0.4215
```
`python -m experiments.regression` printed no `grad_norm` lines.

The logged value is one combined norm over all four parameters, so the generator and discriminator gradients are mixed together. If you want to tell which side is blowing up or vanishing, separate generator and discriminator norms would be more useful, but I haven't added that.