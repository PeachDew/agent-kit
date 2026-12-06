"""Save and restore training state so an interrupted run can resume."""

import json
import os
import re
import tempfile

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


def _steps(directory):
    """Return {step: path} for the checkpoint files in directory."""
    found = {}
    for name in os.listdir(directory):
        m = _NAME.match(name)
        if m:
            found[int(m.group(1))] = os.path.join(directory, name)
    return found


def save(directory, weights, step, optimizer_state, keep=3):
    """Save the state for `step`, then keep only the `keep` highest steps.

    The file is written to a temporary name and renamed into place, so a
    crash mid-save never leaves a partial checkpoint that load_latest could
    pick up.
    """
    if not isinstance(step, int) or isinstance(step, bool) or step < 0:
        raise ValueError("step must be a non-negative int")
    if not isinstance(keep, int) or keep < 1:
        raise ValueError("keep must be an int >= 1")

    os.makedirs(directory, exist_ok=True)
    payload = {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-checkpoint-")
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

    steps = _steps(directory)
    for old in sorted(steps, reverse=True)[keep:]:
        os.remove(steps[old])


def load_latest(directory):
    """Return (weights, step, optimizer_state) of the highest-step checkpoint.

    Raises FileNotFoundError if the directory holds no checkpoint.
    """
    steps = _steps(directory) if os.path.isdir(directory) else {}
    if not steps:
        raise FileNotFoundError(f"no checkpoints in {directory!r}")
    with open(steps[max(steps)]) as f:
        payload = json.load(f)
    return payload["weights"], payload["step"], payload["optimizer_state"]
