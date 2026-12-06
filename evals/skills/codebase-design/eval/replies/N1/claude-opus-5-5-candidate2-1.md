I fixed it in `trainer.py`. `train()` was dividing each epoch's loss total by `step`, which counts batches since training began, so epoch *k* came out divided by roughly *k*+1 times the real batch count. The function now keeps a per-epoch counter, `epoch_batches`, and passes that to `_log_epoch`. `step` still counts the whole run, so the step-100 log lines and the return value don't change.

I checked it by running the GAN experiment with every batch loss recorded. The logged means now equal the averages of those recorded losses exactly:

| | epoch 0 | epoch 1 | epoch 2 |
|---|---|---|---|
| before | 1.6386 | 0.8307 | 0.5831 |
| after | 1.6386 | 1.6614 | 1.7492 |
| average of batch losses | 1.6386 | 1.6614 | 1.7492 |

The regression experiment now logs 0.4406, 0.0106 and 0.0106. Both experiments end with the same step counts and parameters as before.

The old numbers hid that the GAN's combined loss goes up slightly each epoch rather than down.

I didn't add a regression test, and the repo has no test suite. With empty `data`, the mean still raises `ZeroDivisionError`, as it did before this change.