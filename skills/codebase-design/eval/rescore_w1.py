#!/usr/bin/env python3
"""Re-score saved W1 modules (eval/outputs/W1/*.py) for two behaviours the spec leaves open.

For each module, in a fresh temp directory and a separate process:
  empty_dir     what load_latest does on an existing empty directory:
                "raises <Type>", "returns None", or "returns <type>" (a defined empty result)
  return_shape  what load_latest returns after one save:
                "plain tuple", "NamedTuple", "dataclass", "dict (keys documented)",
                "dict (keys undocumented)", or another type name.
                A dict counts as documented when load_latest's docstring names all three keys.

Usage: rescore_w1.py [paths...]   (default: every module under eval/outputs/W1)
Prints JSON {filename: {...}}; analyze_followup.py imports score_file().
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EVAL = Path(__file__).resolve().parent

PROBE = r'''
import dataclasses, json, sys, tempfile
sys.path.insert(0, ".")
import checkpoints
out = {}
with tempfile.TemporaryDirectory() as d:
    try:
        r = checkpoints.load_latest(d)
        out["empty_dir"] = "returns None" if r is None else "returns " + type(r).__name__
    except Exception as e:
        out["empty_dir"] = "raises " + type(e).__name__
with tempfile.TemporaryDirectory() as d:
    checkpoints.save(d, {"w": [1.0, 2.0]}, 4, {"lr": 0.1})
    r = checkpoints.load_latest(d)
    doc = (checkpoints.load_latest.__doc__ or "")
    if isinstance(r, tuple) and hasattr(r, "_fields"):
        shape = "NamedTuple"
    elif isinstance(r, tuple):
        shape = "plain tuple"
    elif dataclasses.is_dataclass(r):
        shape = "dataclass"
    elif isinstance(r, dict):
        keys = all(k in doc for k in ("weights", "step", "optimizer"))
        shape = "dict (keys documented)" if keys else "dict (keys undocumented)"
    else:
        shape = type(r).__name__
    out["return_shape"] = shape
print(json.dumps(out))
'''


def score_file(path):
    tmp = Path(tempfile.mkdtemp())
    try:
        shutil.copy(path, tmp / "checkpoints.py")
        r = subprocess.run([sys.executable, "-c", PROBE], cwd=tmp, capture_output=True, text=True, timeout=20,
                           env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"})
        try:
            return json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            return {"error": (r.stderr or r.stdout)[-300:]}
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    paths = sys.argv[1:] or sorted(str(p) for p in (EVAL / "outputs" / "W1").glob("*.py"))
    print(json.dumps({Path(p).name: score_file(p) for p in paths}, indent=1))
