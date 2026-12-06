"""Save training state as it goes and resume from the newest save.

Each checkpoint is one JSON file named ``ckpt-<step>.json`` under the
checkpoint directory. Files are written to a temporary name, flushed to disk,
and then renamed into place, so an interrupted save never leaves a partial
checkpoint that ``load_latest`` would pick up.
"""

import json
import os
import re
import tempfile

_NAME_RE = re.compile(r"^ckpt-(\d+)\.json$")
_TMP_PREFIX = ".ckpt-tmp-"


def _checkpoint_path(directory, step):
    return os.path.join(directory, f"ckpt-{step:012d}.json")


def _list_checkpoints(directory):
    """Return (step, path) pairs for complete checkpoints, sorted by step."""
    found = []
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return found
    for name in names:
        m = _NAME_RE.match(name)
        if m:
            found.append((int(m.group(1)), os.path.join(directory, name)))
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
    """Save the state for ``step`` and keep only the ``keep`` newest checkpoints.

    Saving a step that already exists replaces that checkpoint.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError(f"keep must be a positive int, got {keep!r}")

    os.makedirs(directory, exist_ok=True)
    data = json.dumps(
        {"step": step, "weights": weights, "optimizer_state": optimizer_state}
    )

    fd, tmp_path = tempfile.mkstemp(prefix=_TMP_PREFIX, dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, _checkpoint_path(directory, step))
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise
    _fsync_dir(directory)

    checkpoints = _list_checkpoints(directory)
    for _, path in checkpoints[:-keep]:
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


def load_latest(directory):
    """Return ``(weights, step, optimizer_state)`` of the highest-step checkpoint.

    Returns ``None`` if ``directory`` holds no checkpoints.
    """
    checkpoints = _list_checkpoints(directory)
    if not checkpoints:
        return None
    _, path = checkpoints[-1]
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["weights"], data["step"], data["optimizer_state"]
