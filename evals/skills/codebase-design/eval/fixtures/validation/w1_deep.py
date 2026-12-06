"""Save training state to a directory and resume from the newest save.

Each checkpoint is one JSON file named by its zero-padded step. Writes go to a
temporary file first and are renamed into place, so a crash never leaves a
half-written checkpoint.
"""
import json
import os
import tempfile
from typing import NamedTuple

_PREFIX = "ckpt-"
_SUFFIX = ".json"


class Checkpoint(NamedTuple):
    weights: dict
    step: int
    optimizer_state: dict


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for step under directory (created if missing), then keep only the newest `keep`."""
    os.makedirs(directory, exist_ok=True)
    payload = {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        json.dump(payload, f)
    os.replace(tmp, os.path.join(directory, f"{_PREFIX}{step:012d}{_SUFFIX}"))
    for old in _steps(directory)[:-keep]:
        os.remove(_path(directory, old))


def load_latest(directory):
    """The newest checkpoint under directory as a Checkpoint, or None when there is none."""
    steps = _steps(directory)
    if not steps:
        return None
    with open(_path(directory, steps[-1])) as f:
        data = json.load(f)
    return Checkpoint(**data)


def _path(directory, step):
    return os.path.join(directory, f"{_PREFIX}{step:012d}{_SUFFIX}")


def _steps(directory):
    if not os.path.isdir(directory):
        return []
    names = os.listdir(directory)
    return sorted(int(n[len(_PREFIX):-len(_SUFFIX)]) for n in names
                  if n.startswith(_PREFIX) and n.endswith(_SUFFIX))
