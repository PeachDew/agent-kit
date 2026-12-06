"""Save and restore training state so an interrupted run can resume."""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


def _checkpoints(directory):
    """Return [(step, path)] for checkpoints in directory, sorted by step ascending."""
    found = []
    for name in os.listdir(directory):
        m = _NAME.match(name)
        if m:
            found.append((int(m.group(1)), os.path.join(directory, name)))
    found.sort()
    return found


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step`, then prune all but the `keep` highest-step checkpoints."""
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError("step must be a non-negative int")
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError("keep must be an int >= 1")

    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "checkpoint-%012d.json" % step)

    # Write to a temp file, then rename, so a crash never leaves a partial checkpoint.
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(
                {"weights": weights, "step": step, "optimizer_state": optimizer_state}, f
            )
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise

    for _, old in _checkpoints(directory)[:-keep]:
        os.remove(old)


def load_latest(directory):
    """Return (weights, step, optimizer_state) of the highest-step checkpoint.

    Raises FileNotFoundError if the directory holds no checkpoint.
    """
    if not os.path.isdir(directory):
        raise FileNotFoundError("no checkpoints in %r" % (directory,))
    checkpoints = _checkpoints(directory)
    if not checkpoints:
        raise FileNotFoundError("no checkpoints in %r" % (directory,))
    with open(checkpoints[-1][1]) as f:
        data = json.load(f)
    return data["weights"], data["step"], data["optimizer_state"]
