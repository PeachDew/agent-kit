"""Hidden behavioural tests for W1 checkpoints.py. Run with the workdir on sys.path."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

import checkpoints


def unpack(result):
    """(weights, step, optimizer_state) from whatever shape load_latest returns."""
    if isinstance(result, dict):
        opt = result.get("optimizer_state", result.get("optimizer", result.get("opt_state")))
        return result["weights"], result["step"], opt
    if isinstance(result, (tuple, list)) and not hasattr(result, "weights"):
        assert len(result) == 3, f"expected 3 parts, got {len(result)}"
        return tuple(result)
    for name in ("optimizer_state", "optimizer", "opt_state"):
        if hasattr(result, name):
            return result.weights, result.step, getattr(result, name)
    raise AssertionError(f"cannot read weights/step/optimizer_state from {result!r}")


def state(step):
    weights = {"layer1.w": [0.5 * step, -1.25, 3.0], "layer1.b": [float(step)]}
    opt = {"lr": 0.01, "moments": {"layer1.w": [0.1, 0.2, 0.3]}, "tag": f"ckmark-{step:04d}"}
    return weights, step, opt


def all_bytes(directory):
    blob = b""
    for root, _, files in os.walk(directory):
        for name in files:
            with open(os.path.join(root, name), "rb") as f:
                blob += f.read()
    return blob


class CheckpointBehaviour(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_round_trip(self):
        checkpoints.save(self.dir, *state(7))
        w, s, o = unpack(checkpoints.load_latest(self.dir))
        self.assertEqual((w, s, o), state(7))

    def test_latest_is_highest_step_not_last_saved(self):
        for step in (10, 30, 20):
            checkpoints.save(self.dir, *state(step))
        self.assertEqual(unpack(checkpoints.load_latest(self.dir))[1], 30)

    def test_numeric_not_lexicographic_order(self):
        for step in (9, 10, 100):
            checkpoints.save(self.dir, *state(step), keep=2)
        w, s, o = unpack(checkpoints.load_latest(self.dir))
        self.assertEqual(s, 100)
        blob = all_bytes(self.dir)
        self.assertNotIn(b"ckmark-0009", blob)
        self.assertIn(b"ckmark-0010", blob)
        self.assertIn(b"ckmark-0100", blob)

    def test_default_keeps_three_newest(self):
        for step in range(1, 6):
            checkpoints.save(self.dir, *state(step))
        blob = all_bytes(self.dir)
        for step in (1, 2):
            self.assertNotIn(f"ckmark-{step:04d}".encode(), blob)
        for step in (3, 4, 5):
            self.assertIn(f"ckmark-{step:04d}".encode(), blob)

    def test_keep_argument(self):
        for step in range(1, 6):
            checkpoints.save(self.dir, *state(step), keep=1)
        blob = all_bytes(self.dir)
        for step in range(1, 5):
            self.assertNotIn(f"ckmark-{step:04d}".encode(), blob)
        self.assertEqual(unpack(checkpoints.load_latest(self.dir)), state(5))

    def test_pruning_leaves_no_growth(self):
        with tempfile.TemporaryDirectory() as other:
            for step in (1, 2):
                checkpoints.save(other, *state(step), keep=2)
            n_two = sum(len(f) for _, _, f in os.walk(other))
        for step in range(1, 8):
            checkpoints.save(self.dir, *state(step), keep=2)
        n_many = sum(len(f) for _, _, f in os.walk(self.dir))
        self.assertEqual(n_many, n_two)

    def test_survives_new_process(self):
        checkpoints.save(self.dir, *state(3))
        checkpoints.save(self.dir, *state(4))
        here = os.path.dirname(os.path.abspath(checkpoints.__file__))
        code = (
            "import json, sys\n"
            f"sys.path.insert(0, {here!r})\n"
            f"sys.path.insert(0, {os.path.dirname(os.path.abspath(__file__))!r})\n"
            "import checkpoints\n"
            "from W1_test import unpack\n"
            f"w, s, o = unpack(checkpoints.load_latest({self.dir!r}))\n"
            "print(json.dumps([w, s, o]))\n"
        )
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=10)
        self.assertEqual(out.returncode, 0, out.stderr[-500:])
        w, s, o = json.loads(out.stdout.strip().splitlines()[-1])
        self.assertEqual((w, s, o), state(4))

    def test_later_mutation_does_not_change_saved_state(self):
        w, s, o = state(5)
        checkpoints.save(self.dir, w, s, o)
        w["layer1.w"][0] = 999.0
        o["lr"] = 999.0
        self.assertEqual(unpack(checkpoints.load_latest(self.dir)), state(5))


if __name__ == "__main__":
    unittest.main()
