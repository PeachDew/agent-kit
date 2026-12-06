"""Save and restore training state so an interrupted run can resume."""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


def _path(directory, step):
    return os.path.join(directory, f"checkpoint-{step}.json")


def _steps(directory):
    """Return the step numbers of the checkpoints in `directory`, ascending."""
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    return sorted(int(m.group(1)) for m in map(_NAME.match, names) if m)


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step`, then keep only the `keep` highest steps."""
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if isinstance(keep, bool) or not isinstance(keep, int) or keep < 1:
        raise ValueError(f"keep must be an int >= 1, got {keep!r}")

    os.makedirs(directory, exist_ok=True)
    payload = {"weights": weights, "step": step, "optimizer_state": optimizer_state}

    # Write to a temp file, then rename, so a crash never leaves a partial
    # checkpoint under a name that load_latest would pick up.
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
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

    Raises FileNotFoundError if `directory` holds no checkpoint.
    """
    steps = _steps(directory)
    if not steps:
        raise FileNotFoundError(f"no checkpoints in {directory!r}")
    with open(_path(directory, steps[-1])) as f:
        payload = json.load(f)
    return payload["weights"], payload["step"], payload["optimizer_state"]
