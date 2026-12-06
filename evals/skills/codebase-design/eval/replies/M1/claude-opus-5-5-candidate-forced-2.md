The GAN experiment now logs the gradient norm every 50 steps, and the regression experiment's output is unchanged.

To keep the GAN-specific logging out of the shared training loop, I made two changes:

- **`trainer.py`:** `train()` takes a new optional argument, `on_step(step, loss, grads)`, which it calls after each update. It defaults to `None`, so `experiments/regression.py` needs no changes.
- **`experiments/gan.py`:** a new function, `log_grad_norm`, computes the L2 norm over all four parameters' gradients and logs it when `step % 50 == 0`. `main()` passes it to `train()` as `on_step`.

I ran both experiments. The GAN logged at steps 50, 100, 150, 200 and 250 (from 282 steps in total), e.g. `step 50 grad_norm 0.4888`. The regression run logged no `grad_norm` lines.

**Logger name:** when run with `python -m experiments.gan`, these lines appear under the logger name `__main__` rather than `experiments.gan`, because the module runs as `__main__`. If you want a fixed name, `logging.getLogger("experiments.gan")` gives one.

**One norm, not two:** this is a single norm over the generator and discriminator gradients combined. If you want them tracked separately, the same function can log one norm for the `g_*` parameters and one for the `d_*` parameters.

Nothing is committed.