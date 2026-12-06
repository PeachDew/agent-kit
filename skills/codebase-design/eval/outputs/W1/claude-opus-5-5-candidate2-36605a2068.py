"""Save training state as it goes and resume from the newest save.

Each checkpoint is one JSON file named ``ckpt-<step>.json`` under the
checkpoint directory. Files are written to a temporary name, flushed to disk,
and then renamed into place, so an interruption mid-save never leaves a
partial checkpoint that ``load_latest`` would pick up.
"""

import json
import os
import re
import tempfile

_PREFIX = "ckpt-"
_SUFFIX = ".json"
_NAME_RE = re.compile(r"^ckpt-(\d+)\.json$")


def _checkpoint_path(directory, step):
    return os.path.join(directory, f"{_PREFIX}{step:012d}{_SUFFIX}")


def _list_checkpoints(directory):
    """Return [(step, path)] for complete checkpoints, sorted by step ascending."""
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    found = []
    for name in names:
        match = _NAME_RE.match(name)
        if match:
            found.append((int(match.group(1)), os.path.join(directory, name)))
    found.sort()
    return found


def _fsync_directory(directory):
    # Makes the rename durable. Not supported on every platform (e.g. Windows).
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

    Saving a step that already exists replaces that checkpoint.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError(f"keep must be a positive int, got {keep!r}")

    os.makedirs(directory, exist_ok=True)
    payload = json.dumps(
        {"step": step, "weights": weights, "optimizer_state": optimizer_state}
    )

    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=_SUFFIX)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, _checkpoint_path(directory, step))
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise
    _fsync_directory(directory)

    checkpoints = _list_checkpoints(directory)
    for _, path in checkpoints[:-keep]:
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


def load_latest(directory):
    """Return ``(weights, step, optimizer_state)`` of the highest-step checkpoint.

    Raises FileNotFoundError if ``directory`` holds no checkpoint.
    """
    checkpoints = _list_checkpoints(directory)
    if not checkpoints:
        raise FileNotFoundError(f"no checkpoint found in {directory!r}")
    _, path = checkpoints[-1]
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["weights"], data["step"], data["optimizer_state"]
