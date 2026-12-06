"""Save training state to disk and resume from the newest checkpoint.

Each checkpoint is one JSON file named ``ckpt-<step>.json`` inside the
checkpoint directory. Files are written to a temporary name, flushed to disk,
and then atomically renamed into place, so an interrupted save never leaves a
partial checkpoint where ``load_latest`` would find it.
"""

import json
import os
import re
import tempfile

_NAME_RE = re.compile(r"^ckpt-(\d+)\.json$")
_TMP_PREFIX = ".tmp-ckpt-"


def _checkpoint_path(directory, step):
    return os.path.join(directory, "ckpt-%012d.json" % step)


def _list_checkpoints(directory):
    """Return ``(step, path)`` pairs for complete checkpoints, sorted by step."""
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


def _fsync_dir(directory):
    # Makes the rename/unlink durable. Not supported on every platform.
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
    """Save the training state for ``step`` and keep only the ``keep`` newest.

    "Newest" means highest step number. Saving a step that already has a
    checkpoint replaces it.
    """
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError("step must be a non-negative int, got %r" % (step,))
    if isinstance(keep, bool) or not isinstance(keep, int) or keep < 1:
        raise ValueError("keep must be a positive int, got %r" % (keep,))

    os.makedirs(directory, exist_ok=True)
    payload = {"step": step, "weights": weights, "optimizer_state": optimizer_state}
    data = json.dumps(payload).encode("utf-8")

    fd, tmp_path = tempfile.mkstemp(prefix=_TMP_PREFIX, dir=directory)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, _checkpoint_path(directory, step))
    except BaseException:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass
        raise
    _fsync_dir(directory)

    checkpoints = _list_checkpoints(directory)
    for _, path in checkpoints[:-keep]:
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass
    _fsync_dir(directory)


def load_latest(directory):
    """Return ``(weights, step, optimizer_state)`` for the highest step.

    Returns ``None`` if ``directory`` holds no checkpoint (or does not exist),
    so a fresh run can start from scratch.
    """
    checkpoints = _list_checkpoints(directory)
    if not checkpoints:
        return None
    _, path = checkpoints[-1]
    with open(path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload["weights"], payload["step"], payload["optimizer_state"]
