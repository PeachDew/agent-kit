"""Save and restore training state (weights, step, optimizer state)."""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


def _checkpoints(directory):
    """Return [(step, path)] for existing checkpoints, sorted by step ascending."""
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
    payload = {"weights": weights, "step": step, "optimizer_state": optimizer_state}

    # Write to a temp file, then rename, so an interrupted save never leaves a
    # partial checkpoint that load_latest would pick up.
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".part")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(payload, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, os.path.join(directory, f"checkpoint-{step}.json"))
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
    if not os.path.isdir(directory):
        raise FileNotFoundError(f"no checkpoints in {directory!r}")
    existing = _checkpoints(directory)
    if not existing:
        raise FileNotFoundError(f"no checkpoints in {directory!r}")
    with open(existing[-1][1]) as f:
        payload = json.load(f)
    return payload["weights"], payload["step"], payload["optimizer_state"]
