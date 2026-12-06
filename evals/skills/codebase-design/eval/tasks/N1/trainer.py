"""Shared training loop for the experiments in this repository."""
import logging
import random

log = logging.getLogger(__name__)


def batches(data, batch_size, rng):
    """Yield shuffled minibatches of data."""
    order = list(range(len(data)))
    rng.shuffle(order)
    for start in range(0, len(order), batch_size):
        yield [data[i] for i in order[start:start + batch_size]]


def _log_epoch(epoch, total_loss, n_batches):
    log.info("epoch %d mean loss %.4f", epoch, total_loss / n_batches)


def train(model, data, epochs=1, lr=0.01, batch_size=16, seed=0):
    """Fit model to data with minibatch gradient descent.

    model needs a `params` dict of floats and a `loss_and_grads(batch)` method
    returning (loss, grads), where grads has the same keys as params. Updates
    model.params in place, logs the mean batch loss of each epoch, and returns
    the number of steps taken.
    """
    rng = random.Random(seed)
    step = 0
    for epoch in range(epochs):
        epoch_total = 0.0
        for i, batch in enumerate(batches(data, batch_size, rng), 1):
            loss, grads = model.loss_and_grads(batch)
            for name, g in grads.items():
                model.params[name] -= lr * g
            epoch_total += loss
            step += 1
            if step % 100 == 0:
                log.info("epoch %d step %d loss %.4f", epoch, step, loss)
        _log_epoch(epoch, epoch_total, step)
    return step
