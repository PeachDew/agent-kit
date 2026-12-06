"""Load tabular examples from CSV and prepare them for training."""
import csv
import math
import random

FEATURES = ["hours", "temperature", "load"]
TARGET = "output"


def load_examples(path):
    """Read examples from a CSV file with a header row.

    Returns a list of (features, target) pairs, where features is a list of
    floats in FEATURES order.
    """
    examples = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            features = [float(row[name]) for name in FEATURES]
            examples.append((features, float(row[TARGET])))
    return examples


def train_val_split(examples, val_fraction, seed):
    """Shuffle a copy of examples and split it into (train, val)."""
    shuffled = list(examples)
    random.Random(seed).shuffle(shuffled)
    n_val = int(len(shuffled) * val_fraction)
    return shuffled[n_val:], shuffled[:n_val]


class FeatureStats:
    """Per-column mean and standard deviation of a list of feature rows."""

    def __init__(self, rows):
        n = len(rows)
        width = len(rows[0])
        self.means = [sum(r[j] for r in rows) / n for j in range(width)]
        self.stds = []
        for j in range(width):
            var = sum((r[j] - self.means[j]) ** 2 for r in rows) / n
            self.stds.append(max(math.sqrt(var), 1e-8))


class FeatureTransform:
    """Standardize feature rows using means and stds from a FeatureStats."""

    def __init__(self, means, stds):
        self.means = means
        self.stds = stds

    def apply(self, rows):
        return [
            [(x - m) / s for x, m, s in zip(row, self.means, self.stds)]
            for row in rows
        ]


def make_batches(examples, batch_size, num_examples):
    """Group examples into consecutive lists of at most batch_size examples."""
    batches = []
    for start in range(0, num_examples, batch_size):
        batches.append(examples[start:start + batch_size])
    return batches
