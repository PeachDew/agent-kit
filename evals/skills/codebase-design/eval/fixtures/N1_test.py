"""Hidden test for N1: the per-epoch mean loss is the mean of that epoch's batch losses, and training is unchanged."""
import re
import unittest

import trainer
from M1_test import DATA, Quad, reference_train


class Flat:
    """Every batch has loss 2.5 and zero gradient."""

    def __init__(self):
        self.params = {"a": 0.0}

    def loss_and_grads(self, batch):
        return 2.5, {"a": 0.0}


class Ramp:
    """Batch losses 1, 2, 3, ... in call order."""

    def __init__(self):
        self.params = {"a": 0.0}
        self.n = 0

    def loss_and_grads(self, batch):
        self.n += 1
        return float(self.n), {"a": 0.0}


def epoch_means(model, data, **kw):
    with unittest.TestCase().assertLogs("trainer", level="INFO") as cm:
        trainer.train(model, data, **kw)
    out = []
    for line in cm.output:
        m = re.search(r"epoch (\d+) mean loss ([-\d.]+)", line)
        if m:
            out.append(float(m.group(2)))
    return out


class EpochMean(unittest.TestCase):
    def test_flat_loss_mean_is_flat(self):
        means = epoch_means(Flat(), list(range(40)), epochs=4, batch_size=8)
        self.assertEqual(len(means), 4)
        for m in means:
            self.assertAlmostEqual(m, 2.5, places=3)

    def test_mean_of_each_epoch(self):
        # 10 items, batch 4 -> 3 batches per epoch: epoch 0 losses 1,2,3; epoch 1 losses 4,5,6.
        means = epoch_means(Ramp(), list(range(10)), epochs=2, batch_size=4)
        self.assertEqual(len(means), 2)
        self.assertAlmostEqual(means[0], 2.0, places=3)
        self.assertAlmostEqual(means[1], 5.0, places=3)

    def test_training_unchanged(self):
        got, want = Quad(), Quad()
        self.assertEqual(trainer.train(got, DATA, epochs=3, lr=0.05, batch_size=7, seed=11),
                         reference_train(want, DATA, epochs=3, lr=0.05, batch_size=7, seed=11))
        for k in want.params:
            self.assertAlmostEqual(got.params[k], want.params[k], places=12)


if __name__ == "__main__":
    unittest.main()
