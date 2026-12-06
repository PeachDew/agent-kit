"""Save training state periodically and resume from the newest checkpoint.

Each checkpoint is one JSON file named ``ckpt-<step>.json`` in the checkpoint
directory. Files are written to a temporary name, flushed to disk, and then
atomically renamed, so an interruption mid-save never leaves a partial
checkpoint that ``load_latest`` would pick up.
"""

import json
import os
import re
import tempfile

_NAME_RE = re.compile(r"^ckpt-(\d+)\.json$")


def _checkpoint_name(step):
    return "ckpt-%012d.json" % step


def _list_checkpoints(directory):
    """Return (step, path) pairs for complete checkpoints, sorted by step."""
    found = []
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return found
    for name in names:
        match = _NAME_RE.match(name)
        if match:
            found.append((int(match.group(1)), os.path.join(directory, name)))
    found.sort()
    return found


def _fsync_directory(directory):
    # Makes the rename durable on POSIX; not supported on Windows.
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
        raise ValueError("step must be a non-negative int, got %r" % (step,))
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError("keep must be a positive int, got %r" % (keep,))

    os.makedirs(directory, exist_ok=True)
    payload = {"step": step, "weights": weights, "optimizer_state": optimizer_state}
    # Serialize before touching the filesystem so bad input leaves no files.
    data = json.dumps(payload)

    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-ckpt-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, os.path.join(directory, _checkpoint_name(step)))
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise
    _fsync_directory(directory)

    # Prune only after the new checkpoint is safely in place.
    checkpoints = _list_checkpoints(directory)
    for _, path in checkpoints[:-keep]:
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


def load_latest(directory):
    """Return ``(weights, step, optimizer_state)`` from the highest-step checkpoint.

    Raises FileNotFoundError if ``directory`` holds no checkpoint.
    """
    checkpoints = _list_checkpoints(directory)
    if not checkpoints:
        raise FileNotFoundError("no checkpoint found in %r" % (directory,))
    _, path = checkpoints[-1]
    with open(path, encoding="utf-8") as f:
        payload = json.load(f)
    return payload["weights"], payload["step"], payload["optimizer_state"]
