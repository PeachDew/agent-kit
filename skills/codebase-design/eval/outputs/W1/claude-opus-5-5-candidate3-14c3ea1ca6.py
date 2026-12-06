"""Save training state as a run progresses and resume from the newest save.

Each checkpoint is one JSON file named ``step-<step>.json`` in the checkpoint
directory. Files are written to a temporary name, flushed to disk, and then
renamed into place, so an interrupted save never leaves a partial checkpoint
that ``load_latest`` would pick up.
"""

import json
import os
import re
import tempfile
from typing import Any, Dict, List, NamedTuple, Optional

_CHECKPOINT_NAME = re.compile(r"^step-(\d+)\.json$")


class Checkpoint(NamedTuple):
    weights: Dict[str, List[float]]
    step: int
    optimizer_state: Dict[str, Any]


def _checkpoint_steps(directory: str) -> List[int]:
    """Return the steps of the checkpoints in ``directory``, lowest first."""
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    steps = []
    for name in names:
        match = _CHECKPOINT_NAME.match(name)
        if match:
            steps.append(int(match.group(1)))
    return sorted(steps)


def _path(directory: str, step: int) -> str:
    return os.path.join(directory, f"step-{step}.json")


def save(
    directory: str,
    weights: Dict[str, List[float]],
    step: int,
    optimizer_state: Dict[str, Any],
    keep: int = 3,
) -> None:
    """Save the state for ``step`` under ``directory``, creating it if needed.

    Saving a step that already has a checkpoint replaces it. Afterwards only
    the ``keep`` checkpoints with the highest steps remain; this can remove the
    checkpoint just written if ``keep`` newer ones already exist.

    Raises ValueError if ``step`` is not a non-negative int or ``keep`` < 1,
    and TypeError if the state is not JSON-serializable.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError(f"keep must be an int >= 1, got {keep!r}")

    # Serialize before touching the filesystem so bad input leaves no trace.
    payload = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )

    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, _path(directory, step))
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise
    _fsync_directory(directory)

    for old_step in _checkpoint_steps(directory)[:-keep]:
        try:
            os.remove(_path(directory, old_step))
        except FileNotFoundError:
            pass


def load_latest(directory: str) -> Optional[Checkpoint]:
    """Return the checkpoint with the highest step in ``directory``.

    Returns None if the directory has no checkpoints or does not exist, which
    is the normal state before the first save of a fresh run.
    """
    steps = _checkpoint_steps(directory)
    if not steps:
        return None
    with open(_path(directory, steps[-1]), encoding="utf-8") as f:
        data = json.load(f)
    return Checkpoint(
        weights=data["weights"],
        step=data["step"],
        optimizer_state=data["optimizer_state"],
    )


def _fsync_directory(directory: str) -> None:
    """Persist the rename itself; not supported on every platform."""
    try:
        fd = os.open(directory, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)
