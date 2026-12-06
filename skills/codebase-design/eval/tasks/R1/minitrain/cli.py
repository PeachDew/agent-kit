"""Train a linear model on a CSV file and report validation metrics.

Usage: python -m minitrain.cli data/sample.csv [--run-dir DIR] [--lr LR]
"""
import argparse
import logging
import tempfile

from . import data, storage, train
from .model import LinearModel, compute_metrics, weight_report


class LoggingSink:
    """Send per-epoch metrics to a standard library logging.Logger."""

    def __init__(self, logger):
        self._logger = logger

    def record(self, epoch, metrics):
        text = " ".join(f"{k}={v:.4f}" for k, v in sorted(metrics.items()))
        self._logger.info("epoch %d %s", epoch, text)


def run_example(data_path, run_root, sink, lr=0.05, epochs=30, task_name=""):
    """Train on data_path, keep the latest checkpoint and metrics under run_root.

    Per-epoch metrics go to sink.record(epoch, metrics). Returns the
    validation metrics of the final model.
    """
    examples = data.load_examples(data_path)
    train_set, val_set = data.train_val_split(examples, 0.2, seed=0)

    stats = data.FeatureStats([x for x, _ in train_set])
    transform = data.FeatureTransform(stats.means, stats.stds)
    train_set = list(zip(transform.apply([x for x, _ in train_set]),
                         [y for _, y in train_set]))
    val_set = list(zip(transform.apply([x for x, _ in val_set]),
                       [y for _, y in val_set]))
    batches = data.make_batches(train_set, 8, len(train_set))

    model = LinearModel(len(data.FEATURES))
    optimizer = train.make_optimizer("momentum", lr)
    tracker = train.LossTracker()
    run = storage.RunDirectory(run_root)

    previous = None
    for epoch in range(epochs):
        optimizer.lr = train.cosine_schedule(epoch, epochs, lr)
        loss = train.fit_model(model, batches, optimizer, 1, task_name)[-1]
        tracker.update(loss)
        mse, mae, _, _ = compute_metrics(model, val_set)
        sink.record(epoch, {"train_loss": loss, "val_mse": mse, "val_mae": mae})
        storage.append_metrics(run.metrics_path, epoch, {"train_loss": loss, "val_mse": mse})

        path = run.checkpoint_path(epoch)
        storage.save_checkpoint(path, model, epoch)
        if previous is not None:
            storage.delete_checkpoint(previous)
        previous = path
        if tracker.should_stop(patience=5):
            break

    print(weight_report(model))
    print(tracker.summary())
    return compute_metrics(model, val_set)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Train a linear model on a CSV file.")
    parser.add_argument("data")
    parser.add_argument("--run-dir", default=None)
    parser.add_argument("--lr", type=float, default=0.05)
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--task", default="")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    run_root = args.run_dir or tempfile.mkdtemp(prefix="minitrain-")
    sink = LoggingSink(logging.getLogger("minitrain"))
    mse, mae, worst, n = run_example(args.data, run_root, sink, args.lr,
                                     args.epochs, args.task)
    print(f"validation over {n} examples: mse={mse:.4f} mae={mae:.4f} max={worst:.4f}")


if __name__ == "__main__":
    main()
