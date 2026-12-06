"""Save training state as it goes and resume from the newest save.

Each checkpoint is one JSON file named ``ckpt-<step>.json`` in the checkpoint
directory. Files are written to a temporary name, flushed to disk, then
renamed into place, so an interrupted save never leaves a partial checkpoint
that ``load_latest`` would pick up.
"""

import json
import os
import re
import tempfile
from typing import NamedTuple, Optional

_NAME = re.compile(r"^ckpt-(\d+)\.json$")


class Checkpoint(NamedTuple):
    weights: dict
    step: int
    optimizer_state: dict


def _checkpoint_steps(directory):
    """Return {step: path} for every complete checkpoint in directory."""
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return {}
    steps = {}
    for name in names:
        match = _NAME.match(name)
        if match:
            steps[int(match.group(1))] = os.path.join(directory, name)
    return steps


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step` under `directory`, then keep only the
    `keep` checkpoints with the highest steps.

    Creates `directory` if needed. Saving a step that already exists replaces
    it. Raises ValueError if `step` is not a non-negative int or `keep` < 1,
    and TypeError if the state is not JSON-serialisable.
    """
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if keep < 1:
        raise ValueError(f"keep must be at least 1, got {keep!r}")

    data = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )

    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, os.path.join(directory, f"ckpt-{step}.json"))
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise

    steps = _checkpoint_steps(directory)
    for old_step in sorted(steps, reverse=True)[keep:]:
        try:
            os.remove(steps[old_step])
        except FileNotFoundError:
            pass


def load_latest(directory) -> Optional[Checkpoint]:
    """Return the checkpoint with the highest step under `directory`, or
    None if there is none (including when `directory` does not exist).
    """
    steps = _checkpoint_steps(directory)
    if not steps:
        return None
    with open(steps[max(steps)]) as f:
        data = json.load(f)
    return Checkpoint(data["weights"], data["step"], data["optimizer_state"])
