"""Fit y = a*x + b to noisy synthetic data."""
import logging
import random

from trainer import train


class LineModel:
    def __init__(self):
        self.params = {"a": 0.0, "b": 0.0}

    def loss_and_grads(self, batch):
        a, b = self.params["a"], self.params["b"]
        n = len(batch)
        errors = [(a * x + b - y, x) for x, y in batch]
        loss = sum(e * e for e, _ in errors) / n
        grads = {
            "a": sum(2 * e * x for e, x in errors) / n,
            "b": sum(2 * e for e, _ in errors) / n,
        }
        return loss, grads


def make_data(n, seed=0):
    rng = random.Random(seed)
    data = []
    for _ in range(n):
        x = rng.uniform(-2, 2)
        data.append((x, 3.0 * x - 1.0 + rng.gauss(0, 0.1)))
    return data


def main():
    logging.basicConfig(level=logging.INFO, format="%(name)s %(message)s")
    model = LineModel()
    steps = train(model, make_data(2000), epochs=3, lr=0.05)
    print(f"regression: {steps} steps, a={model.params['a']:.3f} b={model.params['b']:.3f}")


if __name__ == "__main__":
    main()
