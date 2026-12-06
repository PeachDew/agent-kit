"""Save training state as it goes and resume from the newest save.

Each checkpoint is one JSON file named ``ckpt-<step>.json`` under the
checkpoint directory. Files are written to a temporary name, flushed to disk,
and then renamed into place, so an interrupted save never leaves a partial
checkpoint that ``load_latest`` could pick up.
"""

import json
import os
import re
import tempfile

_NAME_RE = re.compile(r"^ckpt-(\d+)\.json$")


def _checkpoint_name(step):
    return "ckpt-%012d.json" % step


def _list_checkpoints(directory):
    """Return (step, path) pairs for complete checkpoints, lowest step first."""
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
    """Save the training state for ``step`` under ``directory``.

    Saving the same step again replaces that checkpoint. Afterwards only the
    ``keep`` checkpoints with the highest step numbers remain.
    """
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError("step must be a non-negative int, got %r" % (step,))
    if isinstance(keep, bool) or not isinstance(keep, int) or keep < 1:
        raise ValueError("keep must be a positive int, got %r" % (keep,))

    os.makedirs(directory, exist_ok=True)
    payload = json.dumps(
        {"step": step, "weights": weights, "optimizer_state": optimizer_state}
    )

    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(payload)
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

    for _, path in _list_checkpoints(directory)[:-keep]:
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


def load_latest(directory):
    """Return ``(weights, step, optimizer_state)`` for the highest step.

    Raises FileNotFoundError if ``directory`` holds no checkpoint.
    """
    checkpoints = _list_checkpoints(directory)
    if not checkpoints:
        raise FileNotFoundError("no checkpoint found in %r" % (directory,))
    _, path = checkpoints[-1]
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["weights"], data["step"], data["optimizer_state"]
