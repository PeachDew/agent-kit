The GAN experiment now logs the gradient norm every 50 steps. I ran both experiments to check: `python -m experiments.gan` printed `grad_norm` 5 times (steps 50 to 250 of 282), and `python -m experiments.regression` printed none, with the same output as before.

- **`trainer.py`:** `train()` takes a new optional argument, `grad_norm_every`, which defaults to `None` (no logging). When it is set, the loop logs `epoch E step N grad_norm X` before that step's parameter update. Step numbers match the existing loss lines.
- **`experiments/gan.py`:** passes `grad_norm_every=50`.

The norm is one L2 norm over all four parameters, so the generator and discriminator gradients are combined in one number. If you want to watch generator–discriminator balance, logging a separate norm for each network would be more useful. I haven't added that.

Nothing is committed.