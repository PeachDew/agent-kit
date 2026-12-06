"""Save training state as it goes and resume from the newest save.

Each checkpoint is one JSON file named ``checkpoint-<step>.json`` under the
checkpoint directory. Files are written to a temporary name, fsynced, and
renamed into place, so an interrupted save never leaves a partial checkpoint
that ``load_latest`` would pick up.
"""

import json
import os
import re
import tempfile
from typing import Any, Dict, List, NamedTuple, Optional

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


class Checkpoint(NamedTuple):
    weights: Dict[str, List[float]]
    step: int
    optimizer_state: Dict[str, Any]


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for ``step`` under ``directory``, then keep only the
    ``keep`` checkpoints with the highest steps.

    Creates ``directory`` if needed. Saving a step that already exists
    replaces it. Raises ValueError if ``step`` is not a non-negative int or
    ``keep`` is less than 1, and TypeError if the state is not
    JSON-serialisable.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError(f"keep must be an int >= 1, got {keep!r}")

    # Serialise before touching the disk so bad input leaves no trace.
    data = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )

    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, os.path.join(directory, f"checkpoint-{step}.json"))
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise
    _fsync_dir(directory)

    for old_step in sorted(_steps(directory), reverse=True)[keep:]:
        os.remove(os.path.join(directory, f"checkpoint-{old_step}.json"))


def load_latest(directory) -> Optional[Checkpoint]:
    """Return the checkpoint with the highest step under ``directory``, or
    None if the directory is missing or holds no checkpoints yet.
    """
    steps = _steps(directory)
    if not steps:
        return None
    path = os.path.join(directory, f"checkpoint-{max(steps)}.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return Checkpoint(data["weights"], data["step"], data["optimizer_state"])


def _steps(directory):
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    return [int(m.group(1)) for m in map(_NAME.match, names) if m]


def _fsync_dir(directory):
    # Makes the rename durable on POSIX; directories cannot be opened on Windows.
    try:
        fd = os.open(directory, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
