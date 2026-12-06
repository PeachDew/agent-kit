"""Save training state as a run progresses and resume from the newest save.

Each checkpoint is one JSON file under the checkpoint directory, named by its
step. Files are written to a temporary name and renamed into place, so a run
interrupted mid-save leaves the previous checkpoints intact and never leaves a
partial checkpoint that `load_latest` would pick up.
"""

import json
import os
import re
import tempfile
from dataclasses import dataclass

_NAME = re.compile(r"^step-(\d+)\.json$")


@dataclass
class Checkpoint:
    weights: dict  # parameter name -> list of floats
    step: int
    optimizer_state: dict


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the training state for `step` under `directory`, then prune.

    Creates `directory` if needed. Saving a step that already exists replaces
    it. Afterwards only the `keep` checkpoints with the highest steps remain;
    older ones are deleted. Other files in `directory` are left alone.

    `weights` maps parameter names to lists of floats; `optimizer_state` must
    be JSON-serialisable. Raises ValueError if `step` is not a non-negative int
    or `keep` is less than 1, and TypeError if the state is not serialisable.
    """
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if keep < 1:
        raise ValueError(f"keep must be at least 1, got {keep!r}")

    # Serialise before touching the disk so bad state cannot leave debris.
    payload = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )

    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".part")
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

    for old_step in sorted(_steps(directory), reverse=True)[keep:]:
        os.remove(os.path.join(directory, f"step-{old_step}.json"))


def load_latest(directory):
    """Return the Checkpoint with the highest step under `directory`.

    Returns None if `directory` does not exist or holds no checkpoints, so a
    fresh run and a resumed run can share one code path.
    """
    steps = _steps(directory)
    if not steps:
        return None
    with open(os.path.join(directory, f"step-{max(steps)}.json")) as f:
        data = json.load(f)
    return Checkpoint(data["weights"], data["step"], data["optimizer_state"])


def _steps(directory):
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    return [int(m.group(1)) for m in map(_NAME.match, names) if m]
