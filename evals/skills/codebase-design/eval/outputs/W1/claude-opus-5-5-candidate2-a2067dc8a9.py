"""Save training state as it goes and resume from the newest save.

Each checkpoint is one JSON file named ``ckpt-<step>.json`` under the
checkpoint directory. Files are written to a temporary name, flushed to disk
and then renamed into place, so an interruption mid-save never leaves a
partial checkpoint where ``load_latest`` would pick it up.
"""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^ckpt-(\d+)\.json$")


def _checkpoint_name(step):
    return f"ckpt-{step:012d}.json"


def _list_checkpoints(directory):
    """Return ``(step, path)`` pairs for checkpoints in ``directory``, oldest first."""
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    found = []
    for name in names:
        match = _NAME.match(name)
        if match:
            found.append((int(match.group(1)), os.path.join(directory, name)))
    found.sort()
    return found


def _fsync_dir(directory):
    # Makes the rename itself durable. Not supported on every platform.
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


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for ``step`` under ``directory``, keeping the ``keep`` newest.

    Saving a step that already has a checkpoint replaces it. Raises
    ``ValueError`` if ``step`` is not a non-negative int or ``keep`` < 1, and
    ``TypeError``/``ValueError`` if the state is not JSON-serialisable.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError(f"keep must be a positive int, got {keep!r}")

    # Serialise before touching the disk so bad input leaves no files behind.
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
        os.replace(tmp_path, os.path.join(directory, _checkpoint_name(step)))
    except BaseException:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass
        raise
    _fsync_dir(directory)

    checkpoints = _list_checkpoints(directory)
    for _, path in checkpoints[:-keep]:
        os.unlink(path)


def load_latest(directory):
    """Return ``(weights, step, optimizer_state)`` from the highest-step checkpoint.

    Returns ``None`` if ``directory`` holds no checkpoints or does not exist.
    """
    checkpoints = _list_checkpoints(directory)
    if not checkpoints:
        return None
    _, path = checkpoints[-1]
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["weights"], data["step"], data["optimizer_state"]
