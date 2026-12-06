The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged.

**Change:**
- `train()` in `trainer.py` takes a new optional argument, `grad_norm_every`, which is off by default.
- When it's set, `train()` logs the norm on the same `trainer` logger as the existing loss lines, like this: `epoch 0 step 50 grad_norm 0.4888`.
- `experiments/gan.py` passes `grad_norm_every=50`; nothing else does.

**Checked:** I ran both experiments. The GAN logged at steps 50, 100, 150, 200 and 250 (282 steps in total). The regression run printed no grad-norm lines.

**What the number is:** one combined norm (the square root of the sum of squared gradients) over all four parameters, so the generator and discriminator are measured together. In a GAN, separate norms for the two networks usually tell you more about which side is unstable. I can split it into two numbers if you want that.