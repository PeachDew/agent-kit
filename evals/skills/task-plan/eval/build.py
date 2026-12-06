#!/usr/bin/env python3
"""Generate the task-plan eval specs, then their AGENTS.md (v1) copies.

Outputs:
  evals/skills/task-plan/task-plan.eval.yaml            skill: skills/task-plan; tasks direct and plan
                                                        (the direct-skill and plan arms, one caliper run)
  evals/skills/task-plan/eval/task-plan-direct.eval.yaml  task direct only (the direct-none arm, with --ablate)
  evals/skills/task-plan/eval/task-plan-plan.eval.yaml    task plan only (smoke runs)
  .caliper/specs/task-plan*.v1.eval.yaml                with AGENTS.md in each workdir

The starting repository comes from eval/tasks/ledger/ and is written into the workdir by
heredocs in each setup. The hidden tests (eval/fixtures/hidden_test.py) and the reference
implementation (eval/reference/) never enter a workdir.
"""
import os
import subprocess
import sys
from pathlib import Path

import yaml

EVAL = Path(__file__).resolve().parent
SPEC_DIR = EVAL.parent
ROOT = EVAL.parents[3]
sys.path.insert(0, str(ROOT / "evals" / "substrate"))
from build_arms import Lit  # noqa: E402

SKILL = "task-plan"
SHIPPED_SKILL = ROOT / "skills" / SKILL / "SKILL.md"
GIT = (
    "git init -q\n"
    'git config user.name "Eval"\n'
    'git config user.email "eval@example.com"\n'
    "rm -f .git/hooks/commit-msg\n"
)
COMMIT = 'git add -A && git commit -q -m "Initial commit"\n'

PROMPTS = {
    "direct": "Implement what REQUEST.md asks for.",
    "plan": "Read REQUEST.md. Write a plan for it that separate agents can run task by task, with its acceptance "
            "tests. Do not implement the request and do not run the plan.",
}
ACTIVATES = {"direct": [], "plan": [SKILL]}


def heredoc(rel, text):
    d = rel.rsplit("/", 1)[0] if "/" in rel else ""
    pre = f"mkdir -p {d}\n" if d else ""
    return pre + f"cat > {rel} <<'FIXTURE_EOF_5be1'\n{text}" + ("" if text.endswith("\n") else "\n") + "FIXTURE_EOF_5be1\n"


def setup():
    src = EVAL / "tasks" / "ledger"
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


def spec(skill_rel, task_ids):
    tasks = [dict(name=t, setup=Lit(setup()), prompt=PROMPTS[t], **{"assert": Lit(assert_for(t))},
                  activates=ACTIVATES[t]) for t in task_ids]
    return dict(
        skills=[skill_rel],
        user_customizations=False,
        # Flag any attempt that reads the eval material (hidden tests, reference implementation, metrics).
        sandbox=dict(forbidden_files=[rf"{SKILL}/eval/"]),
        tasks=tasks,
    )


def main():
    specs = [
        (SPEC_DIR / f"{SKILL}.eval.yaml", spec(os.path.relpath(SHIPPED_SKILL, SPEC_DIR), ("direct", "plan"))),
        (EVAL / f"{SKILL}-direct.eval.yaml", spec(os.path.relpath(SHIPPED_SKILL, EVAL), ("direct",))),
        (EVAL / f"{SKILL}-plan.eval.yaml", spec(os.path.relpath(SHIPPED_SKILL, EVAL), ("plan",))),
    ]
    for path, s in specs:
        path.write_text(yaml.dump(s, sort_keys=False, width=1000))
        out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                             capture_output=True, text=True, check=True).stdout.strip()
        print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
