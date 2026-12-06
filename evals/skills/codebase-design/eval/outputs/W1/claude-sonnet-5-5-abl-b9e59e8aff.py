"""Save and restore training state (weights, step, optimizer state)."""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


def _checkpoints(directory):
    """Return [(step, path)] for finished checkpoints, sorted by step ascending."""
    found = []
    for name in os.listdir(directory):
        m = _NAME.match(name)
        if m:
            found.append((int(m.group(1)), os.path.join(directory, name)))
    found.sort()
    return found


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step` under `directory`, then prune to the `keep` newest."""
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError("step must be a non-negative int")
    if not isinstance(keep, int) or keep < 1:
        raise ValueError("keep must be an int >= 1")

    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "checkpoint-%012d.json" % step)
    payload = {"weights": weights, "step": step, "optimizer_state": optimizer_state}

    # Write to a temp file, flush to disk, then rename: a crash mid-save never
    # leaves a partial file under a checkpoint name.
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(payload, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise

    try:  # persist the rename itself (not supported on every platform)
        dfd = os.open(directory, os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except OSError:
        pass

    for _, old in _checkpoints(directory)[:-keep]:
        os.unlink(old)


def load_latest(directory):
    """Return (weights, step, optimizer_state) of the highest-step checkpoint.

    Raises FileNotFoundError if `directory` holds no checkpoint.
    """
    ckpts = _checkpoints(directory) if os.path.isdir(directory) else []
    if not ckpts:
        raise FileNotFoundError("no checkpoints in %r" % (directory,))
    with open(ckpts[-1][1]) as f:
        data = json.load(f)
    return data["weights"], data["step"], data["optimizer_state"]
