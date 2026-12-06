"""Save and restore training state so an interrupted run can resume."""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


def _checkpoints(directory):
    """Return [(step, path)] for finished checkpoints, sorted by step."""
    found = []
    for name in os.listdir(directory):
        match = _NAME.match(name)
        if match:
            found.append((int(match.group(1)), os.path.join(directory, name)))
    found.sort()
    return found


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step` under `directory`, then keep only the `keep`
    checkpoints with the highest step numbers.

    The file is written to a temporary name and renamed into place, so an
    interruption never leaves a partial file that looks like a checkpoint.
    Saving an existing step replaces it.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError("step must be a non-negative int")
    if not isinstance(keep, int) or keep < 1:
        raise ValueError("keep must be an int >= 1")

    os.makedirs(directory, exist_ok=True)
    payload = {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    final = os.path.join(directory, "checkpoint-%010d.json" % step)

    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(payload, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, final)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise

    for _, path in _checkpoints(directory)[:-keep]:
        os.unlink(path)


def load_latest(directory):
    """Return (weights, step, optimizer_state) of the highest-step checkpoint.

    Raises FileNotFoundError if `directory` holds no checkpoint.
    """
    if not os.path.isdir(directory):
        raise FileNotFoundError("no checkpoints in %s" % directory)
    found = _checkpoints(directory)
    if not found:
        raise FileNotFoundError("no checkpoints in %s" % directory)
    with open(found[-1][1]) as f:
        payload = json.load(f)
    return payload["weights"], payload["step"], payload["optimizer_state"]
