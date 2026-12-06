"""Save training state as it goes and resume from the newest save after a restart.

Each checkpoint is one JSON file named ``ckpt-<step>.json`` under the checkpoint
directory. Files are written to a temporary file, flushed to disk, and then
renamed into place, so an interruption during ``save`` never leaves a partial
checkpoint behind: the directory holds either the old set of checkpoints or the
new one.
"""

import json
import os
import re
import tempfile

_NAME_RE = re.compile(r"^ckpt-(\d+)\.json$")


def _checkpoint_name(step):
    return f"ckpt-{step:012d}.json"


def _list_checkpoints(directory):
    """Return ``(step, path)`` pairs for the checkpoints in ``directory``, sorted by step."""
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
    """Save the state for ``step`` under ``directory``, keeping the ``keep`` newest checkpoints.

    Saving a step that already has a checkpoint replaces it.
    """
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if isinstance(keep, bool) or not isinstance(keep, int) or keep < 1:
        raise ValueError(f"keep must be a positive int, got {keep!r}")

    os.makedirs(directory, exist_ok=True)
    payload = {"step": step, "weights": weights, "optimizer_state": optimizer_state}
    final_path = os.path.join(directory, _checkpoint_name(step))

    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-ckpt-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, final_path)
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
    """Return ``(weights, step, optimizer_state)`` from the checkpoint with the highest step.

    Returns ``None`` if ``directory`` holds no checkpoints (or does not exist).
    """
    checkpoints = _list_checkpoints(directory)
    if not checkpoints:
        return None
    _, path = checkpoints[-1]
    with open(path, encoding="utf-8") as f:
        payload = json.load(f)
    return payload["weights"], payload["step"], payload["optimizer_state"]
