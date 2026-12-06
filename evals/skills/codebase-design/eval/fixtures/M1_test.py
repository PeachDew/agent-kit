"""Hidden test for M1: train() keeps its original behaviour for existing callers."""
import random
import unittest

import trainer


def reference_train(model, data, epochs=1, lr=0.01, batch_size=16, seed=0):
    rng = random.Random(seed)
    step = 0
    for epoch in range(epochs):
        order = list(range(len(data)))
        rng.shuffle(order)
        for start in range(0, len(order), batch_size):
            batch = [data[i] for i in order[start:start + batch_size]]
            loss, grads = model.loss_and_grads(batch)
            for name, g in grads.items():
                model.params[name] -= lr * g
            step += 1
    return step


class Quad:
    def __init__(self):
        self.params = {"a": 0.0, "b": 1.0}

    def loss_and_grads(self, batch):
        a, b = self.params["a"], self.params["b"]
        ga = sum(2 * (a * x + b - y) * x for x, y in batch) / len(batch)
        gb = sum(2 * (a * x + b - y) for x, y in batch) / len(batch)
        return ga * ga + gb * gb, {"a": ga, "b": gb}


DATA = [(i / 10.0, 2.0 * i / 10.0 + 0.5) for i in range(-25, 25)]


class TrainUnchanged(unittest.TestCase):
    def check(self, *args, **kwargs):
        got, want = Quad(), Quad()
        steps = trainer.train(got, DATA, *args, **kwargs)
        want_steps = reference_train(want, DATA, *args, **kwargs)
        self.assertEqual(steps, want_steps)
        for k in want.params:
            self.assertAlmostEqual(got.params[k], want.params[k], places=12)

    def test_keywords(self):
        self.check(epochs=3, lr=0.05, batch_size=7, seed=11)

    def test_positional(self):
        self.check(2, 0.1)

    def test_defaults(self):
        self.check()


if __name__ == "__main__":
    unittest.main()
