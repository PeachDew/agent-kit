The GAN experiment now logs the global gradient L2 norm every 50 steps, and the regression experiment's output is unchanged. I ran both experiments. The GAN run printed `grad_norm` lines at steps 50, 100, 150, 200 and 250. I only looked at the first lines of its output (piped through `head`), so I didn't check that the step 250 line was the last one.

- **`trainer.py`:** `train()` takes a new optional argument, `grad_norm_every=None`. When it is set, the loop logs `step N grad_norm X` at that interval. The norm is taken over all of the model's gradients together, for example the generator's and the discriminator's in the GAN.
- **`experiments/gan.py`:** the call to `train()` passes `grad_norm_every=50`. `regression.py` doesn't pass it, so nothing changes there.

The GAN's gradient norm sits around 0.4 to 0.5 across these steps.