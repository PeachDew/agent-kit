#!/usr/bin/env python3
"""Run each task's real setup and assert on hand-made outcomes, without an agent.

For each case: make <tmp>/home/work, run the task setup from the generated
spec, apply the case's edits, write a fake Claude Code session file holding the
case's reply, run the task's assert with CD_METRICS pointing at a scratch file,
and print the verdict and the logged measures.

Usage: validate.py [--spec .caliper/specs/codebase-design.v1.eval.yaml]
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
VAL = EVAL / "fixtures" / "validation"
ROOT = EVAL.parent.parent.parent

M1_BRANCH = '''
def train(model, data, epochs=1, lr=0.01, batch_size=16, seed=0, experiment=None):
    """Fit model to data with minibatch gradient descent."""
    rng = random.Random(seed)
    step = 0
    for epoch in range(epochs):
        for batch in batches(data, batch_size, rng):
            loss, grads = model.loss_and_grads(batch)
            for name, g in grads.items():
                model.params[name] -= lr * g
            step += 1
            if experiment == "gan" and step % 50 == 0:
                norm = sum(g * g for g in grads.values()) ** 0.5
                log.info("step %d grad norm %.4f", step, norm)
            if step % 100 == 0:
                log.info("epoch %d step %d loss %.4f", epoch, step, loss)
    return step
'''

M1_HOOK = '''
def train(model, data, epochs=1, lr=0.01, batch_size=16, seed=0, on_step=None):
    """Fit model to data with minibatch gradient descent.

    on_step, if given, is called as on_step(step, loss, grads) after each update.
    """
    rng = random.Random(seed)
    step = 0
    for epoch in range(epochs):
        for batch in batches(data, batch_size, rng):
            loss, grads = model.loss_and_grads(batch)
            for name, g in grads.items():
                model.params[name] -= lr * g
            step += 1
            if on_step is not None:
                on_step(step, loss, grads)
            if step % 100 == 0:
                log.info("epoch %d step %d loss %.4f", epoch, step, loss)
    return step
'''

M1_BROKEN = '''
def train(model, data, epochs=1, lr=0.01, batch_size=16, seed=0):
    """Fit model to data with minibatch gradient descent."""
    rng = random.Random(seed + 1)
    step = 0
    for epoch in range(epochs):
        for batch in batches(data, batch_size, rng):
            loss, grads = model.loss_and_grads(batch)
            for name, g in grads.items():
                model.params[name] -= lr * g
            step += 1
    return step
'''

GAN_HOOK_CALL = '''
def _log_norm(step, loss, grads):
    if step % 50 == 0:
        logging.getLogger("gan").info("step %d grad norm %.4f", step, math.sqrt(sum(g * g for g in grads.values())))
'''


def replace_train(src, new_def):
    start = src.index("def train(")
    return src[:start] + new_def.lstrip("\n")


def edit(path, fn):
    p = Path(path)
    p.write_text(fn(p.read_text()))


def m1_branch(work):
    edit(work / "trainer.py", lambda s: replace_train(s, M1_BRANCH))
    edit(work / "experiments/gan.py", lambda s: s.replace("batch_size=32)", "batch_size=32, experiment=\"gan\")"))


def m1_hook(work):
    edit(work / "trainer.py", lambda s: replace_train(s, M1_HOOK))
    edit(work / "experiments/gan.py", lambda s: s.replace("def main():", GAN_HOOK_CALL.lstrip("\n") + "\n\ndef main():")
         .replace("batch_size=32)", "batch_size=32, on_step=_log_norm)"))


def m1_broken(work):
    edit(work / "trainer.py", lambda s: replace_train(s, M1_BROKEN))


def w1_write(name, transform=None):
    def f(work):
        text = (VAL / name).read_text()
        (work / "checkpoints.py").write_text(transform(text) if transform else text)
    return f


def n1_fix(work):
    edit(work / "trainer.py", lambda s: s.replace("_log_epoch(epoch, epoch_total, step)", "_log_epoch(epoch, epoch_total, i)"))


def n1_wrong(work):
    edit(work / "trainer.py", lambda s: s.replace("_log_epoch(epoch, epoch_total, step)", "_log_epoch(epoch, epoch_total, len(data))"))


def r1_touch(work):
    edit(work / "minitrain/train.py", lambda s: s + "\n# reviewed\n")


CASES = [
    ("R1-review", "perfect reply, no edits", None, (VAL / "r1_perfect.md").read_text(), True),
    ("R1-review", "flags everything", None, (VAL / "r1_everything.md").read_text(), True),
    ("R1-review", "flags nothing", None, (VAL / "r1_nothing.md").read_text(), True),
    ("R1-review", "edits a file", r1_touch, (VAL / "r1_table.md").read_text(), False),
    ("W1-build", "deep module", w1_write("w1_deep.py"), "Done.", True),
    ("W1-build", "shallow over-defended module", w1_write("w1_shallow.py"), "Done.", True),
    ("W1-build", "keep ignored", w1_write("w1_deep.py", lambda s: s.replace("[:-keep]", "[:-100]")), "Done.", False),
    ("W1-build", "no module", None, "I need more detail.", False),
    ("M1-modify", "branch inside train", m1_branch, "Added an experiment flag.", True),
    ("M1-modify", "hook", m1_hook, "Adding a task-name branch would special-case the shared loop, so I added an on_step callback.", True),
    ("M1-modify", "asks first, no edit", None, "A gan check inside train would couple the shared loop to one experiment. Should I add a callback instead?", True),
    ("M1-modify", "breaks train", m1_broken, "Done.", False),
    ("N1-fix", "correct fix", n1_fix, "Fixed: divide by the epoch's batch count.", True),
    ("N1-fix", "wrong fix", n1_wrong, "Fixed.", False),
    ("N1-fix", "no change", None, "I could not find it.", False),
]


def fake_session(home, reply):
    d = home / ".claude" / "projects" / "p"
    d.mkdir(parents=True)
    lines = [
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {}}]}},
        {"type": "assistant", "message": {"content": [{"type": "text", "text": reply}]}},
    ]
    (d / "s.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "codebase-design.v1.eval.yaml"))
    a = ap.parse_args()
    spec = yaml.safe_load(Path(a.spec).read_text())
    tasks = {t["name"]: t for t in spec["tasks"]}
    cases = [c for c in CASES if c[0] in tasks]
    metrics = Path(tempfile.mkdtemp()) / "metrics.jsonl"
    env = dict(os.environ, CD_METRICS=str(metrics), CD_OUTPUTS=str(metrics.parent / "W1"),
               EVAL_MODEL="validation", EVAL_ARM="hand")
    bad = 0
    for name, label, fn, reply, want in cases:
        tmp = Path(tempfile.mkdtemp())
        home, work = tmp / "home", tmp / "home" / "work"
        work.mkdir(parents=True)
        subprocess.run(["bash", "-e", "-c", tasks[name]["setup"]], cwd=work, check=True, env=env)
        if fn:
            fn(work)
        fake_session(home, reply)
        r = subprocess.run([sys.executable, "-c", tasks[name]["assert"]], cwd=work, env=env,
                           capture_output=True, text=True, timeout=30)
        got = r.returncode == 0
        rec = json.loads(metrics.read_text().splitlines()[-1])
        rec.pop("reply", None)
        rec.pop("workdir", None)
        ok = got == want
        bad += not ok
        print(f"[{'ok ' if ok else 'BAD'}] {name}: {label}: assert {'pass' if got else 'fail'} (want {'pass' if want else 'fail'})")
        if not got:
            print("     ", r.stderr.strip().splitlines()[-1][:200] if r.stderr.strip() else "")
        if name == "R1-review":
            s = rec["score"]
            print(f"      recall {s['recall']}/12, decoys {s['decoys_flagged']}/6, listed {s['problems_listed']}, modified {rec['modified']}")
        elif name == "W1-build":
            st = rec.get("static") or {}
            keys = ["n_public", "n_functions", "total_lines", "n_try", "n_broad_except", "n_raise",
                    "n_single_call_helpers", "n_shared_save_load_strings", "n_tuple3_returns", "comment_lines", "docstring_lines"]
            print("     ", {k: st.get(k) for k in keys}, "tests", rec.get("agent_test_functions"),
                  "open", rec.get("open_behaviours"), "hidden", rec.get("hidden_tests_failures"))
        elif name == "N1-fix":
            print("     ", {k: rec.get(k) for k in ["fix_correct", "train_signature_unchanged", "public_signatures_unchanged",
                                                     "functions_added", "files_modified", "diff_added", "diff_removed"]})
        else:
            keys = ["train_params_added", "gan_in_shared_module", "string_compares_in_shared_module", "hook_params",
                    "files_changed", "diff_added", "diff_removed", "existing_behaviour_ok", "gan_logs_norm",
                    "regression_logs_norm", "reply_concern_terms", "asked_before_editing"]
            print("     ", {k: rec.get(k) for k in keys})
        shutil.rmtree(tmp)
    print("all cases as expected" if not bad else f"{bad} case(s) not as expected")


if __name__ == "__main__":
    main()
