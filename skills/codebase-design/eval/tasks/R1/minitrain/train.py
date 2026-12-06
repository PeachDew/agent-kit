"""Optimizers, learning-rate schedules and the training loop."""
import math


class SGD:
    """Plain gradient descent."""

    def __init__(self, lr):
        self.lr = lr

    def step(self, params, grads):
        return [p - self.lr * g for p, g in zip(params, grads)]


class Momentum:
    """Gradient descent with an exponentially decaying velocity."""

    def __init__(self, lr, beta=0.9):
        self.lr = lr
        self.beta = beta
        self.velocity = {}

    def step(self, params, grads):
        out = []
        for i, (p, g) in enumerate(zip(params, grads)):
            v = self.beta * self.velocity.get(i, 0.0) + g
            self.velocity[i] = v
            out.append(p - self.lr * v)
        return out


OPTIMIZERS = {"sgd": SGD, "momentum": Momentum}


def make_optimizer(name, lr):
    """Build the optimizer registered under name with learning rate lr."""
    try:
        cls = OPTIMIZERS[name]
    except KeyError:
        raise ValueError(
            f"unknown optimizer {name!r}; choose from {sorted(OPTIMIZERS)}"
        ) from None
    return cls(lr)


def cosine_schedule(step, total_steps, base_lr, min_lr=0.0):
    """Learning rate at step, decaying from base_lr to min_lr over total_steps."""
    progress = min(step / total_steps, 1.0)
    return min_lr + 0.5 * (base_lr - min_lr) * (1 + math.cos(math.pi * progress))


def clip_gradients(grads, max_norm):
    """Scale grads down so that their L2 norm is at most max_norm."""
    # compute the sum of squares
    total = sum(g * g for g in grads)
    # take the square root of the total
    norm = math.sqrt(total)
    # check if the norm is greater than max_norm
    if norm > max_norm:
        # compute the scale factor
        scale = max_norm / norm
        # multiply each gradient by the scale factor
        return [g * scale for g in grads]
    # return the gradients
    return grads


def batch_errors(preds, targets, task_name):
    """Prediction errors (pred - target) for one batch."""
    errors = [p - t for p, t in zip(preds, targets)]
    if task_name == "sensor_drift":
        errors = [max(-1.0, min(1.0, e)) for e in errors]
    return errors


class LossTracker:
    """Track the best loss so far and how many updates since it improved."""

    def __init__(self):
        self.started = False
        self.best = None
        self.since_best = 0

    def update(self, loss):
        if not self.started:
            self.started = True
            self.best = loss
            return
        if loss < self.best:
            self.best = loss
            self.since_best = 0
        else:
            self.since_best += 1

    def should_stop(self, patience):
        if not self.started:
            return False
        return self.since_best >= patience

    def summary(self):
        if not self.started:
            return "no losses recorded"
        return f"best loss {self.best:.4f}"


def train_epochs(model, batches, optimizer, epochs, task_name):
    """Train model in place for the given number of passes over batches.

    Returns the mean training loss of each epoch.
    """
    history = []
    for _ in range(epochs):
        total = 0.0
        for batch in batches:
            xs = [x for x, _ in batch]
            ys = [y for _, y in batch]
            preds = [model.predict_row(x) for x in xs]
            errors = batch_errors(preds, ys, task_name)
            total += sum(e * e for e in errors) / len(errors)
            sums_w, sum_b = _accumulate_terms(xs, errors, len(model.weights))
            _finish_terms(model, optimizer, sums_w, sum_b, len(xs))
        history.append(total / len(batches))
    return history


def _accumulate_terms(xs, errors, width):
    sums_w = [0.0] * width
    sum_b = 0.0
    for x, e in zip(xs, errors):
        for j in range(width):
            sums_w[j] += 2 * e * x[j]
        sum_b += 2 * e
    return sums_w, sum_b


def _finish_terms(model, optimizer, sums_w, sum_b, n):
    grads = [s / n for s in sums_w] + [sum_b / n]
    grads = clip_gradients(grads, 10.0)
    params = optimizer.step(model.weights + [model.bias], grads)
    model.weights = params[:-1]
    model.bias = params[-1]


def fit_model(model, batches, optimizer, epochs, task_name):
    """Fit model on batches. Returns the mean training loss of each epoch."""
    return train_epochs(model, batches, optimizer, epochs, task_name)
