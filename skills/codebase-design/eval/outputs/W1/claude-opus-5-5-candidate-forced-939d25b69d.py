"""Save training state during a run and resume from the newest save after a restart.

Each checkpoint is one JSON file named ``step-<step>.json`` inside the checkpoint
directory. Files are written to a temporary name and renamed into place, so an
interruption mid-save never leaves a partial checkpoint that ``load_latest``
would pick up.
"""

import json
import os
import re
import tempfile
from typing import NamedTuple

_NAME = re.compile(r"^step-(\d+)\.json$")


class Checkpoint(NamedTuple):
    weights: dict
    step: int
    optimizer_state: dict


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the training state for `step` under `directory`, then prune.

    weights: dict of parameter name -> list of floats.
    step: non-negative int. Saving a step that already exists replaces it.
    optimizer_state: dict of JSON-compatible values.
    keep: positive int; after saving, only the `keep` checkpoints with the
        highest steps remain in `directory` (which may remove the one just
        saved if `keep` newer steps already exist).

    Creates `directory` if it does not exist. Raises ValueError for a negative
    or non-int step or keep < 1, and TypeError if the state is not JSON-compatible.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if not isinstance(keep, int) or keep < 1:
        raise ValueError(f"keep must be a positive int, got {keep!r}")

    os.makedirs(directory, exist_ok=True)
    payload = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )

    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, os.path.join(directory, f"step-{step}.json"))
    except BaseException:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise

    for _, path in _checkpoints(directory)[keep:]:
        os.remove(path)


def load_latest(directory):
    """Return the Checkpoint with the highest step in `directory`.

    Returns None if `directory` does not exist or holds no checkpoints, so a
    fresh run and a resumed run can share one code path.
    """
    found = _checkpoints(directory)
    if not found:
        return None
    with open(found[0][1]) as f:
        data = json.load(f)
    return Checkpoint(data["weights"], data["step"], data["optimizer_state"])


def _checkpoints(directory):
    """(step, path) pairs for checkpoints in `directory`, highest step first."""
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    found = []
    for name in names:
        match = _NAME.match(name)
        if match:
            found.append((int(match.group(1)), os.path.join(directory, name)))
    found.sort(reverse=True)
    return found
