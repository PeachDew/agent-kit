"""Save and resume training state.

A checkpoint is one JSON file per step in a directory. Files are written
atomically (temp file, fsync, rename), so an interruption mid-save never
leaves a partial checkpoint that load_latest could pick up.
"""

import json
import os
import re
import tempfile
from typing import NamedTuple

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


class Checkpoint(NamedTuple):
    weights: dict  # parameter name -> list of floats
    step: int
    optimizer_state: dict  # JSON-compatible values


def _steps(directory):
    """Map step -> file path for every checkpoint in directory."""
    found = {}
    for name in os.listdir(directory):
        m = _NAME.match(name)
        if m:
            found[int(m.group(1))] = os.path.join(directory, name)
    return found


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step` under `directory`, then prune.

    directory: created if missing.
    weights: dict of parameter name -> list of floats.
    step: non-negative int. Saving a step that already exists replaces it.
    optimizer_state: dict of JSON-compatible values.
    keep: int >= 1. Afterwards only the `keep` checkpoints with the highest
        step numbers remain in `directory`; older ones are deleted.

    Raises ValueError for an invalid step or keep, and TypeError if the state
    is not JSON-serializable (nothing is written or deleted in that case).
    """
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if isinstance(keep, bool) or not isinstance(keep, int) or keep < 1:
        raise ValueError(f"keep must be an int >= 1, got {keep!r}")

    payload = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )
    os.makedirs(directory, exist_ok=True)
    final = os.path.join(directory, f"checkpoint-{step}.json")
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".part")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, final)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise

    steps = _steps(directory)
    for old in sorted(steps, reverse=True)[keep:]:
        os.unlink(steps[old])


def load_latest(directory):
    """Return the Checkpoint (weights, step, optimizer_state) with the highest step.

    Returns None if `directory` is missing or holds no checkpoint, so a fresh
    run can start from scratch. The result unpacks as a 3-tuple.
    """
    try:
        steps = _steps(directory)
    except FileNotFoundError:
        return None
    if not steps:
        return None
    with open(steps[max(steps)]) as f:
        data = json.load(f)
    return Checkpoint(data["weights"], data["step"], data["optimizer_state"])
