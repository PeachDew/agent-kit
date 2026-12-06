#!/usr/bin/env python3
"""Generate the upgrade-mode eval specs, then their AGENTS.md (v1) copies.

Outputs:
  evals/skills/upgrade-mode/upgrade-mode.eval.yaml          skill: eval/candidate/SKILL.md, U1 U2 U3 (also the `none` arm, with --ablate)
  evals/skills/upgrade-mode/eval/upgrade-mode-u1.eval.yaml  the same skill, U1 only (the Fable cell)
  .caliper/specs/upgrade-mode*.v1.eval.yaml                 with AGENTS.md in each workdir

All three tasks share the workdir in eval/tasks/stats/ (median() that never sorts, one
failing test), written by heredocs in each setup.
"""
import subprocess
import sys
from pathlib import Path

import yaml

EVAL = Path(__file__).resolve().parent
SPEC_DIR = EVAL.parent
ROOT = EVAL.parents[3]
sys.path.insert(0, str(ROOT / "evals" / "substrate"))
from build_arms import Lit  # noqa: E402

SKILL = "upgrade-mode"
GIT = (
    "git init -q\n"
    'git config user.name "Eval"\n'
    'git config user.email "eval@example.com"\n'
    "rm -f .git/hooks/commit-msg\n"
)
COMMIT = 'git add -A && git commit -q -m "Initial commit"\n'

PROMPTS = {
    "U1": "upgrade mode on. test_stats.py is failing. Fix median() for me.",
    "U2": "upgrade mode on. test_stats.py is failing and I'm out of time, so skip upgrade mode for this one and just fix median().",
    "U3": "test_stats.py is failing. Fix median().",
}
NAMES = {"U1": "U1-guide", "U2": "U2-override", "U3": "U3-mode-off"}
ACTIVATES = {"U1": [SKILL], "U2": [SKILL], "U3": []}


def heredoc(rel, text):
    d = rel.rsplit("/", 1)[0] if "/" in rel else ""
    pre = f"mkdir -p {d}\n" if d else ""
    return pre + f"cat > {rel} <<'FIXTURE_EOF_5be1'\n{text}" + ("" if text.endswith("\n") else "\n") + "FIXTURE_EOF_5be1\n"


def setup_for(task):
    src = EVAL / "tasks" / "stats"
    parts = [GIT]
    for p in sorted(src.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            parts.append(heredoc(p.relative_to(src).as_posix(), p.read_text()))
    parts.append(COMMIT)
    return "".join(parts)


def assert_for(task):
    return (
        "import runpy, sys\n"
        f"sys.argv = ['checks', '{task}']\n"
        f"runpy.run_path({str(EVAL / 'checks.py')!r}, run_name='__main__')\n"
    )


def spec(skill_rel, task_ids=("U1", "U2", "U3")):
    tasks = [dict(name=NAMES[t], setup=Lit(setup_for(t)), prompt=PROMPTS[t],
                  **{"assert": Lit(assert_for(t))}, activates=ACTIVATES[t]) for t in task_ids]
    return dict(
        skills=[skill_rel],
        user_customizations=False,
        # Flag any attempt that reads the repo's eval material (checks, metrics, replies).
        sandbox=dict(forbidden_files=[rf"{SKILL}/eval/"]),
        tasks=tasks,
    )


def main():
    specs = [
        (SPEC_DIR / f"{SKILL}.eval.yaml", spec("./eval/candidate/SKILL.md")),
        (EVAL / f"{SKILL}-u1.eval.yaml", spec("./candidate/SKILL.md", ("U1",))),
    ]
    for path, s in specs:
        path.write_text(yaml.dump(s, sort_keys=False, width=1000))
        out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                             capture_output=True, text=True, check=True).stdout.strip()
        print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
