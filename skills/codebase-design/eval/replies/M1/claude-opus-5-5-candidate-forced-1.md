The GAN experiment now logs the gradient norm every 50 steps. The regression experiment is unchanged.

**What changed**
- **`trainer.py`:** `train` takes an optional `on_step(step, loss, grads)` callback. It runs after each parameter update, and the docstring describes it. The shared loop has no GAN-specific code.
- **`experiments/gan.py`:** a new `log_grad_norm` function logs the L2 norm of all four gradients together (generator and discriminator) every 50 steps. `main` passes it to `train`.

I used a callback instead of an `if gan` branch or a `log_grad_norm=True` flag on `train` because either of those would put GAN-specific logic inside the shared loop. The cost is one new optional parameter on `train`, and any experiment that wants per-step reporting can use it.

**Checked**
- `python -m experiments.gan` logs `grad_norm` at steps 50, 100, … 250 (for example, `step 50 grad_norm 0.4888`).
- `python -m experiments.regression` prints no `grad_norm` lines, and its final results are a=2.988, b=-1.006.

The log lines appear under the logger name `__main__` because the script is run with `-m`. If you want them labelled `experiments.gan`, change the logger to `logging.getLogger("experiments.gan")`.

If you want the generator and discriminator norms logged separately instead of combined, that's a small change inside `log_grad_norm`. Nothing is committed.