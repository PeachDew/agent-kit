"""Save and restore training state so an interrupted run can resume."""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


def _path(directory, step):
    return os.path.join(directory, "checkpoint-%012d.json" % step)


def _steps(directory):
    """Return the sorted step numbers of the checkpoints in directory."""
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    return sorted(int(m.group(1)) for m in map(_NAME.match, names) if m)


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step`, then prune all but the `keep` newest checkpoints.

    The file is written to a temporary name and renamed into place, so a crash
    mid-save never leaves a partial checkpoint that load_latest could pick up.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError("step must be a non-negative int")
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError("keep must be an int >= 1")

    os.makedirs(directory, exist_ok=True)
    payload = {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".part")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(payload, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, _path(directory, step))
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise

    for old in _steps(directory)[:-keep]:
        os.remove(_path(directory, old))


def load_latest(directory):
    """Return (weights, step, optimizer_state) of the highest-step checkpoint.

    Raises FileNotFoundError if directory holds no checkpoint.
    """
    steps = _steps(directory)
    if not steps:
        raise FileNotFoundError("no checkpoints in %r" % (directory,))
    with open(_path(directory, steps[-1])) as f:
        payload = json.load(f)
    return payload["weights"], payload["step"], payload["optimizer_state"]
