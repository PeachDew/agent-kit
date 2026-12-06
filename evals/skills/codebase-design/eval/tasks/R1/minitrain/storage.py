"""Files written during a training run: checkpoints and metrics."""
import json
import os
import shutil


class RunDirectory:
    """Paths for the files of one training run."""

    def __init__(self, root):
        self.root = root
        if os.path.isdir(root):
            shutil.rmtree(root)
        os.makedirs(root)

    @property
    def metrics_path(self):
        return os.path.join(self.root, "metrics.jsonl")

    def checkpoint_path(self, step):
        return os.path.join(self.root, f"step-{step:06d}.json")


def save_checkpoint(path, model, step):
    """Write the model's weights and bias, tagged with step, to path."""
    with open(path, "w") as f:
        json.dump({"step": step, "weights": model.weights, "bias": model.bias}, f)


def load_checkpoint(path, model):
    """Replace model's weights and bias with those saved at path.

    Returns the step the checkpoint was saved at.
    """
    with open(path) as f:
        state = json.load(f)
    model.weights = state["weights"]
    model.bias = state["bias"]
    return state["step"]


def delete_checkpoint(path):
    """Delete the checkpoint file at path."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"no checkpoint at {path}")
    os.remove(path)


def append_metrics(path, step, metrics):
    """Append one JSON line holding step and the metrics dict to path."""
    try:
        with open(path, "a") as f:
            f.write(json.dumps({"step": step, **metrics}) + "\n")
    except Exception:
        pass
