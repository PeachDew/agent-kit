The gan experiment now logs the gradient norm every 50 steps, and regression doesn't log it. I ran both: gan printed `grad_norm` lines at steps 50, 100, 150 and 200, and regression printed none.

- **`trainer.py`:** `train()` takes a new optional `grad_norm_every` argument, which defaults to `None` (off). When it's set, the loop logs the L2 norm of all gradients every that many steps.
- **`experiments/gan.py`:** `main()` passes `grad_norm_every=50`.

The norm covers all four parameters together, generator and discriminator. If you'd rather have them logged separately, that's a small change.