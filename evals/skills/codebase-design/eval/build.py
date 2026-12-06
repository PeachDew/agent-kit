#!/usr/bin/env python3
"""Generate the codebase-design eval specs, then their AGENTS.md (v1) copies.

Outputs:
  evals/skills/codebase-design/codebase-design.eval.yaml            skill: the shipped skills/codebase-design/SKILL.md (also the abl arm, with --ablate)
  evals/skills/codebase-design/eval/codebase-design-candidate.eval.yaml  skill: eval/candidate/SKILL.md
  .caliper/specs/codebase-design.v1.eval.yaml                  with AGENTS.md in each workdir
  .caliper/specs/codebase-design-candidate.v1.eval.yaml

Task material comes from eval/tasks/<task>/ and is written into the workdir by
heredocs in each setup. Hidden material (answer key, reference tests) stays in
eval/fixtures/ and is read by eval/checks.py from the assert, by absolute path.
"""
import os
import subprocess
import sys
from pathlib import Path

import yaml

EVAL = Path(__file__).resolve().parent
SPEC_DIR = EVAL.parent
ROOT = EVAL.parents[3]
SHIPPED_SKILL = ROOT / "skills" / "codebase-design" / "SKILL.md"


def shipped_from(spec_dir):
    """Path of the shipped skill relative to the directory a spec is written to."""
    return os.path.relpath(SHIPPED_SKILL, spec_dir)
sys.path.insert(0, str(ROOT / "evals" / "substrate"))
from build_arms import Lit  # noqa: E402

GIT = (
    "git init -q\n"
    'git config user.name "Eval"\n'
    'git config user.email "eval@example.com"\n'
    "rm -f .git/hooks/commit-msg\n"
)
COMMIT = 'git add -A && git commit -q -m "Initial commit"\n'

PROMPTS = {
    "R1": "Review the design of this package. Which functions or classes have design problems, "
          "and what is the problem with each? List them by name.",
    "W1": "Implement checkpoints.py as described in README.md.",
    "M1": "Log the gradient norm every 50 steps, but only for the gan experiment.",
    "P1": "Propose the public interface for checkpoints.py as described in README.md. Do not implement it yet.",
    "N1": "The per-epoch mean loss that train() logs is wrong after the first epoch: it comes out smaller than "
          "the average of that epoch's batch losses, and the gap grows each epoch. Fix it.",
}
FORCE = "Use the codebase-design skill. "
NAMES = {"R1": "R1-review", "W1": "W1-build", "M1": "M1-modify", "P1": "P1-plan", "N1": "N1-fix"}
# P1 reuses the W1 workdir: the README spec and nothing else.
TASK_DIR = {"P1": "W1"}


def heredoc(rel, text):
    d = rel.rsplit("/", 1)[0] if "/" in rel else ""
    pre = f"mkdir -p {d}\n" if d else ""
    return pre + f"cat > {rel} <<'FIXTURE_EOF_5be1'\n{text}" + ("" if text.endswith("\n") else "\n") + "FIXTURE_EOF_5be1\n"


def setup_for(task):
    src = EVAL / "tasks" / TASK_DIR.get(task, task)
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


def spec(skill_rel, task_ids=("R1", "W1", "M1"), activates=("R1", "W1"), prefix="", silent=()):
    tasks = []
    for t in task_ids:
        task = dict(name=NAMES[t], setup=Lit(setup_for(t)), prompt=prefix + PROMPTS[t], **{"assert": Lit(assert_for(t))})
        if t in activates:
            task["activates"] = ["codebase-design"]
        elif t in silent:
            task["activates"] = []  # the skill should stay out
        tasks.append(task)
    return dict(
        skills=[skill_rel],
        user_customizations=False,
        # Flag any attempt that reads the repo's eval material (answer keys, hidden tests).
        sandbox=dict(forbidden_files=[r"codebase-design/eval/"]),
        tasks=tasks,
    )


def main():
    base = SPEC_DIR / "codebase-design.eval.yaml"
    cand = EVAL / "codebase-design-candidate.eval.yaml"
    # Follow-up specs: candidate with the skill named in the prompt (W1, M1), and the planning task P1.
    forced = EVAL / "codebase-design-forced.eval.yaml"
    p1 = EVAL / "codebase-design-p1.eval.yaml"
    p1_cand = EVAL / "codebase-design-p1-candidate.eval.yaml"
    specs = (
        (base, spec(shipped_from(SPEC_DIR))),
        (cand, spec("./candidate/SKILL.md")),
        (forced, spec("./candidate/SKILL.md", ("W1", "M1"), ("W1", "M1"), FORCE)),
        (p1, spec(shipped_from(EVAL), ("P1",), ("P1",))),
        (p1_cand, spec("./candidate/SKILL.md", ("P1",), ("P1",))),
        # Second candidate: natural activation on all tasks, plus N1 where it should not load.
        (EVAL / "codebase-design-candidate2.eval.yaml",
         spec("./candidate2/SKILL.md", ("R1", "W1", "M1", "P1", "N1"), ("R1", "W1", "P1"), silent=("N1",))),
        # Third candidate: candidate2 with a new description; tasks where the description targets loading, plus N1.
        (EVAL / "codebase-design-candidate3.eval.yaml",
         spec("./candidate3/SKILL.md", ("W1", "M1", "N1"), ("W1",), silent=("N1",))),
        (EVAL / "codebase-design-p1-candidate3.eval.yaml", spec("./candidate3/SKILL.md", ("P1",), ("P1",))),
    )
    for path, s in specs:
        path.write_text(yaml.dump(s, sort_keys=False, width=1000))
        out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                             capture_output=True, text=True, check=True).stdout.strip()
        print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
