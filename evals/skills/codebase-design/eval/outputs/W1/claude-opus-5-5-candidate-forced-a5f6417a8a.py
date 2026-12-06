"""Save training state as it goes and resume from the newest save after a restart.

Each checkpoint is one JSON file named by its step under the checkpoint
directory. Files are written to a temporary name and renamed into place, so an
interrupted save never leaves a partial checkpoint that `load_latest` would read.
"""

import json
import os
import re
import tempfile
from typing import NamedTuple, Optional

_NAME = re.compile(r"^step-(\d+)\.json$")


class Checkpoint(NamedTuple):
    weights: dict
    step: int
    optimizer_state: dict


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the training state for `step` under `directory`, then keep only the
    `keep` checkpoints with the highest steps and delete the rest.

    weights: dict of parameter name -> list of floats.
    step: non-negative int. Saving a step that already exists replaces it.
    optimizer_state: dict of JSON-compatible values.
    keep: positive int.

    Creates `directory` if it does not exist. Raises ValueError for a negative
    or non-int step or a keep below 1, and TypeError if the state is not
    JSON-serialisable.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if not isinstance(keep, int) or keep < 1:
        raise ValueError(f"keep must be a positive int, got {keep!r}")

    os.makedirs(directory, exist_ok=True)
    data = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )

    # Write to a temp file in the same directory and rename it into place: the
    # rename is atomic, so a crash leaves either the old state or the new one.
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, os.path.join(directory, f"step-{step}.json"))
    except BaseException:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise

    for old_step in sorted(_steps(directory), reverse=True)[keep:]:
        os.remove(os.path.join(directory, f"step-{old_step}.json"))


def load_latest(directory) -> Optional[Checkpoint]:
    """Return the checkpoint with the highest step under `directory` as a
    Checkpoint(weights, step, optimizer_state), or None if there is none
    (including when `directory` does not exist).
    """
    steps = _steps(directory)
    if not steps:
        return None
    with open(os.path.join(directory, f"step-{max(steps)}.json")) as f:
        data = json.load(f)
    return Checkpoint(data["weights"], data["step"], data["optimizer_state"])


def _steps(directory):
    """Steps of the checkpoints present in `directory`; other files are ignored."""
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    return [int(m.group(1)) for m in map(_NAME.match, names) if m]
