"""Save and restore training state so an interrupted run can resume."""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


def _name(step):
    return f"checkpoint-{step:012d}.json"


def _checkpoints(directory):
    """Return [(step, filename)] sorted by ascending step."""
    found = []
    for entry in os.listdir(directory):
        m = _NAME.match(entry)
        if m:
            found.append((int(m.group(1)), entry))
    return sorted(found)


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step` under `directory`, keeping the `keep` newest."""
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError("step must be a non-negative int")
    if keep < 1:
        raise ValueError("keep must be at least 1")

    os.makedirs(directory, exist_ok=True)
    payload = {"weights": weights, "step": step, "optimizer_state": optimizer_state}

    # Write to a temp file, then rename, so a crash never leaves a partial
    # checkpoint under a name load_latest would pick up.
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(payload, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, os.path.join(directory, _name(step)))
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise

    for _, entry in _checkpoints(directory)[:-keep]:
        os.remove(os.path.join(directory, entry))


def load_latest(directory):
    """Return (weights, step, optimizer_state) of the highest-step checkpoint."""
    checkpoints = _checkpoints(directory) if os.path.isdir(directory) else []
    if not checkpoints:
        raise FileNotFoundError(f"no checkpoints in {directory!r}")
    _, entry = checkpoints[-1]
    with open(os.path.join(directory, entry)) as f:
        payload = json.load(f)
    return payload["weights"], payload["step"], payload["optimizer_state"]
