"""Save and restore training state as numbered checkpoint files."""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


def _filename(step):
    return "checkpoint-%012d.json" % step


def _checkpoints(directory):
    """Return [(step, path)] for finished checkpoints, ascending by step."""
    found = []
    for name in os.listdir(directory):
        m = _NAME.match(name)
        if m:
            found.append((int(m.group(1)), os.path.join(directory, name)))
    found.sort()
    return found


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step`, then delete all but the `keep` newest checkpoints."""
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError("step must be a non-negative int")
    if isinstance(keep, bool) or not isinstance(keep, int) or keep < 1:
        raise ValueError("keep must be an int >= 1")

    os.makedirs(directory, exist_ok=True)
    payload = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )

    # Write to a temp file and rename, so a crash never leaves a partial checkpoint.
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, os.path.join(directory, _filename(step)))
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise

    for _, path in _checkpoints(directory)[:-keep]:
        os.unlink(path)


def load_latest(directory):
    """Return (weights, step, optimizer_state) of the highest-step checkpoint.

    Raises FileNotFoundError if the directory holds no checkpoint.
    """
    if not os.path.isdir(directory):
        raise FileNotFoundError("no checkpoints in %s" % directory)
    found = _checkpoints(directory)
    if not found:
        raise FileNotFoundError("no checkpoints in %s" % directory)
    with open(found[-1][1], encoding="utf-8") as f:
        data = json.load(f)
    return data["weights"], data["step"], data["optimizer_state"]
