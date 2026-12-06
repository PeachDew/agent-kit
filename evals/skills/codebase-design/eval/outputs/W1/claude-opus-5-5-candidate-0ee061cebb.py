"""Save training state periodically and resume from the newest save.

Each checkpoint is one JSON file named ``ckpt-<step>.json`` under the
checkpoint directory. Files are written to a temporary name, flushed to disk,
and then atomically renamed into place, so an interruption during ``save``
never leaves a partial checkpoint where ``load_latest`` would pick it up.
"""

import json
import os
import re
import tempfile

_NAME_RE = re.compile(r"^ckpt-(\d+)\.json$")


def _path_for(directory, step):
    return os.path.join(directory, f"ckpt-{step:012d}.json")


def _checkpoints(directory):
    """Return ``[(step, path), ...]`` for complete checkpoints, sorted by step."""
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
    """Save the state for ``step`` and keep only the ``keep`` newest checkpoints.

    Saving a step that already exists replaces that checkpoint.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError(f"keep must be a positive int, got {keep!r}")

    os.makedirs(directory, exist_ok=True)
    payload = {"step": step, "weights": weights, "optimizer_state": optimizer_state}

    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".ckpt-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, _path_for(directory, step))
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise
    _fsync_dir(directory)

    for _, path in _checkpoints(directory)[:-keep]:
        try:
            os.remove(path)
        except FileNotFoundError:
            pass
    _fsync_dir(directory)


def load_latest(directory):
    """Return ``(weights, step, optimizer_state)`` from the highest-step checkpoint.

    Returns ``None`` if ``directory`` holds no checkpoints (or does not exist).
    """
    found = _checkpoints(directory)
    if not found:
        return None
    _, path = found[-1]
    with open(path, encoding="utf-8") as f:
        payload = json.load(f)
    return payload["weights"], payload["step"], payload["optimizer_state"]
