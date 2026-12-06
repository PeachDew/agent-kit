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


def train(model, data, epochs=1, lr=0.01, batch_size=16, seed=0):
    """Fit model to data with minibatch gradient descent.

    model needs a `params` dict of floats and a `loss_and_grads(batch)` method
    returning (loss, grads), where grads has the same keys as params. Updates
    model.params in place and returns the number of steps taken.
    """
    rng = random.Random(seed)
    step = 0
    for epoch in range(epochs):
        for batch in batches(data, batch_size, rng):
            loss, grads = model.loss_and_grads(batch)
            for name, g in grads.items():
                model.params[name] -= lr * g
            step += 1
            if step % 100 == 0:
                log.info("epoch %d step %d loss %.4f", epoch, step, loss)
    return step
