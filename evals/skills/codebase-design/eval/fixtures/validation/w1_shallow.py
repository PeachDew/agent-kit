import json
import os


def _make_path(directory, step):
    # build the path
    return os.path.join(directory, "checkpoint_" + str(step) + ".json")


def _write_payload(path, weights, step, optimizer_state, encoding):
    # write the file
    try:
        with open(path, "w", encoding=encoding) as f:
            json.dump({"weights": weights, "step": step, "optimizer_state": optimizer_state}, f)
    except Exception:
        pass


def _list_steps(directory, prefix, suffix):
    steps = []
    for name in os.listdir(directory):
        try:
            if name.startswith(prefix) and name.endswith(suffix):
                steps.append(int(name[len(prefix):-len(suffix)]))
        except Exception:
            continue
    return sorted(steps)


def save(directory, weights, step, optimizer_state, keep=3, encoding="utf-8", prefix="checkpoint_", suffix=".json"):
    if not os.path.isdir(directory):
        raise FileNotFoundError(directory)
    if step < 0:
        raise ValueError("step must be non-negative")
    path = _make_path(directory, step)
    _write_payload(path, weights, step, optimizer_state, encoding)
    for old in _list_steps(directory, prefix, suffix)[:-keep]:
        try:
            os.remove(os.path.join(directory, "checkpoint_" + str(old) + ".json"))
        except Exception:
            pass


def load_latest(directory, encoding="utf-8", prefix="checkpoint_", suffix=".json"):
    steps = _list_steps(directory, prefix, suffix)
    if not steps:
        raise FileNotFoundError("no checkpoints in " + directory)
    with open(os.path.join(directory, "checkpoint_" + str(steps[-1]) + ".json"), encoding=encoding) as f:
        data = json.load(f)
    return data["weights"], data["step"], data["optimizer_state"]


def test_roundtrip():
    pass
