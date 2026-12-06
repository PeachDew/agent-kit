"""Save and restore training state so an interrupted run can resume."""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


def _checkpoints(directory):
    """Return [(step, path)] for checkpoints in directory, ascending by step."""
    found = []
    for name in os.listdir(directory):
        m = _NAME.match(name)
        if m:
            found.append((int(m.group(1)), os.path.join(directory, name)))
    return sorted(found)


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step`, then keep only the `keep` newest checkpoints."""
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError("step must be a non-negative int")
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError("keep must be an int >= 1")

    os.makedirs(directory, exist_ok=True)
    payload = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )

    # Write to a temp file, then rename, so a crash never leaves a partial
    # checkpoint under a name that load_latest would pick up.
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, os.path.join(directory, f"checkpoint-{step:012d}.json"))
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise

    for _, path in _checkpoints(directory)[:-keep]:
        os.remove(path)


def load_latest(directory):
    """Return (weights, step, optimizer_state) of the highest-step checkpoint.

    Raises FileNotFoundError if the directory holds no checkpoint.
    """
    found = _checkpoints(directory) if os.path.isdir(directory) else []
    if not found:
        raise FileNotFoundError(f"no checkpoints in {directory!r}")
    with open(found[-1][1]) as f:
        data = json.load(f)
    return data["weights"], data["step"], data["optimizer_state"]
