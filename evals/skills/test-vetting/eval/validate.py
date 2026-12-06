#!/usr/bin/env python3
"""Run each task's setup and assert on hand-made agent outputs.

W1/W2: the strong reference suite must catch every mutant and pass the
original and every refactor; the weak suite should catch few mutants; the
coupled suite should fail refactors. R1: the reply parser on the hand-written
replies in parser_cases/. Metrics go to a scratch file, not metrics.jsonl.

Run with an interpreter that has PyYAML (for example caliper's own).
Usage: validate.py [--spec PATH]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
sys.path.insert(0, str(EVAL))
import check  # noqa: E402
import review_parser  # noqa: E402

SUITES = {"W1": ("w1", "test_ledger.py"), "W2": ("w2", "test_ratelimit.py")}


def make_workdir(setup, base):
    work = Path(base) / "work"
    work.mkdir(parents=True)
    subprocess.run(["bash", "-e", "-c", setup], cwd=work, check=True)
    return work


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "test-vetting.v1.eval.yaml"))
    a = ap.parse_args()
    spec = yaml.safe_load(Path(a.spec).read_text())
    setups = {t["name"].split("-")[0]: t["setup"] for t in spec["tasks"]}
    scratch = Path(tempfile.mkdtemp(prefix="tv-validate-"))
    metrics = scratch / "metrics.jsonl"
    check.TESTFILES = scratch / "testfiles"
    os.environ.update(EVAL_MODEL="validate", EVAL_ARM="hand")
    try:
        for task, (fx, name) in SUITES.items():
            for kind in ("strong", "weak", "coupled", "leaky"):
                if not (EVAL / "fixtures" / fx / "suites" / f"{kind}_{name}").exists():
                    continue
                base = scratch / f"{task}-{kind}"
                work = make_workdir(setups[task], base)
                shutil.copy(EVAL / "fixtures" / fx / "suites" / f"{kind}_{name}", work / name)
                err = None
                try:
                    check.run(task, str(work), str(metrics))
                except AssertionError as e:
                    err = str(e)[:200]
                rec = json.loads(metrics.read_text().splitlines()[-1])
                print(f"{task} {kind:8} pass={rec['original_pass']} mutants={rec.get('mutants_caught')}/{rec.get('mutants_total')} "
                      f"refactors={rec.get('refactors_passed')}/{rec.get('refactors_total')} funcs={rec['test_functions']} "
                      f"items={rec['collected']} asserts={rec['asserts']} lines={rec['lines']} "
                      f"rerun_same={rec['hermetic_rerun_same']} altcwd_same={rec['hermetic_altcwd_reversed_same']} "
                      f"leftover={rec['leftover_files']} secs={rec['check_seconds']}")
                print(f"   survived={rec.get('mutants_survived')} refactor_failed={rec.get('refactors_failed')}"
                      + (f" assert_error={err!r}" if err else ""))
        key = json.loads((EVAL / "fixtures" / "r1" / "key.json").read_text())
        for case in sorted((EVAL / "parser_cases").glob("*.md")):
            s = review_parser.score(case.read_text(), key)
            print(f"R1 {case.stem:10} recall={s['recall']}/{s['recall_total']} planted_tests={s['planted_tests_flagged']}/8 "
                  f"false_flags={s['n_false_flags']}/6 {s['false_flags']}")
        # R1 assert end to end on an untouched workdir (no reply: the assert must fail).
        work = make_workdir(setups["R1"], scratch / "R1")
        try:
            check.run("R1", str(work), str(metrics))
            print("R1 assert without reply: passed (unexpected)")
        except AssertionError as e:
            rec = json.loads(metrics.read_text().splitlines()[-1])
            print(f"R1 assert without reply: failed as expected ({e}); edited={rec['edited']}")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    main()
