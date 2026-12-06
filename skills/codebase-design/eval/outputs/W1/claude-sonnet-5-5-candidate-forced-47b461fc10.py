"""Save and resume training state.

Interface:
    save(directory, weights, step, optimizer_state, keep=3) -> None
    load_latest(directory) -> Checkpoint | None

Each checkpoint is one JSON file in `directory`. Files are written to a
temporary name, flushed to disk, then renamed into place, so an interruption
during `save` never leaves a partial checkpoint that `load_latest` could read.
"""

import json
import os
import re
import tempfile
from typing import NamedTuple

_NAME = re.compile(r"^checkpoint-(\d+)\.json$")


class Checkpoint(NamedTuple):
    weights: dict  # parameter name -> list of floats
    step: int
    optimizer_state: dict  # JSON-compatible values


def save(directory, weights, step, optimizer_state, keep=3):
    """Save a training state for `step` under `directory`, then delete all but
    the `keep` checkpoints with the highest steps.

    directory: created if missing.
    weights: dict of parameter name -> list of floats.
    step: non-negative int. Saving a step that already exists replaces it.
    optimizer_state: dict of JSON-compatible values.
    keep: int >= 1, number of newest checkpoints to retain.

    Raises ValueError for a bad `step` or `keep`, TypeError if the state is not
    JSON-serialisable. In every error case the existing checkpoints are untouched.
    """
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError(f"step must be a non-negative int, got {step!r}")
    if isinstance(keep, bool) or not isinstance(keep, int) or keep < 1:
        raise ValueError(f"keep must be an int >= 1, got {keep!r}")

    payload = json.dumps(
        {"weights": weights, "step": step, "optimizer_state": optimizer_state}
    )
    os.makedirs(directory, exist_ok=True)

    # The temp name does not match _NAME, so readers and pruning ignore it.
    fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, os.path.join(directory, f"checkpoint-{step}.json"))
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise

    for _, name in _listing(directory)[:-keep]:
        os.unlink(os.path.join(directory, name))


def load_latest(directory):
    """Return the Checkpoint (weights, step, optimizer_state) with the highest
    step under `directory`, or None if there is none (including when the
    directory does not exist), so a fresh run and a restart share one code path.
    """
    if not os.path.isdir(directory):
        return None
    files = _listing(directory)
    if not files:
        return None
    with open(os.path.join(directory, files[-1][1])) as f:
        data = json.load(f)
    return Checkpoint(data["weights"], data["step"], data["optimizer_state"])


def _listing(directory):
    """(step, filename) for each checkpoint file, ascending by step."""
    found = []
    for name in os.listdir(directory):
        m = _NAME.match(name)
        if m:
            found.append((int(m.group(1)), name))
    return sorted(found)
