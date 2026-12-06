"""Save and resume training state, one JSON file per step under a directory."""

import json
import os
import re
import tempfile
from typing import NamedTuple

_NAME = re.compile(r"^ckpt-(\d+)\.json$")


class Checkpoint(NamedTuple):
    weights: dict  # parameter name -> list of floats
    step: int
    optimizer_state: dict  # JSON-compatible values


def _steps(directory):
    """Steps of the complete checkpoints in `directory`, ascending."""
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    return sorted(int(m.group(1)) for n in names if (m := _NAME.match(n)))


def _path(directory, step):
    return os.path.join(directory, f"ckpt-{step:012d}.json")


def save(directory, weights, step, optimizer_state, keep=3):
    """Save a training state for `step` under `directory`, then prune.

    directory: created if missing.
    weights: dict of parameter name -> list of floats.
    step: non-negative int. Saving a step that already exists replaces it.
    optimizer_state: dict of JSON-compatible values.
    keep: int >= 1. Afterwards only the `keep` highest-step checkpoints remain.

    The write is atomic: if the process dies mid-save, the previous checkpoints
    are untouched and the partial file is never seen by `load_latest`.
    Raises ValueError for a bad `step` or `keep`, TypeError if the state is not
    JSON-serializable.
    """
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if isinstance(keep, bool) or not isinstance(keep, int) or keep < 1:
        raise ValueError(f"keep must be an int >= 1, got {keep!r}")

    data = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, _path(directory, step))
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise

    for old in _steps(directory)[:-keep]:
        os.unlink(_path(directory, old))


def load_latest(directory):
    """Return the checkpoint with the highest step as a `Checkpoint`.

    Returns None if `directory` is missing or holds no checkpoint (a fresh run).
    """
    steps = _steps(directory)
    if not steps:
        return None
    with open(_path(directory, steps[-1])) as f:
        d = json.load(f)
    return Checkpoint(d["weights"], d["step"], d["optimizer_state"])
