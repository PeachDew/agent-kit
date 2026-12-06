The GAN experiment now logs the gradient norm every 50 steps. The regression experiment's output is unchanged.

I gave `train()` in `trainer.py` an optional `grad_norm_every` argument, which is off by default. When it's set, `train()` logs the L2 norm of all gradients combined, taken before each update. `experiments/gan.py` passes `grad_norm_every=50`, and `experiments/regression.py` doesn't pass it.

I ran both experiments to check:
- **GAN:** 5 `grad_norm` lines across its 282 steps, at steps 50, 100, 150, 200 and 250. The first was `trainer epoch 0 step 50 grad_norm 0.4888`.
- **Regression:** no `grad_norm` lines.

The norm covers the generator and discriminator gradients together. Tell me if you want them logged separately.