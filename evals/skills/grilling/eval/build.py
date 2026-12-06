#!/usr/bin/env python3
"""Generate the grilling eval specs, then their AGENTS.md (v1) copies.

Outputs:
  evals/skills/grilling/grilling.eval.yaml          skill: eval/candidate/SKILL.md, G1 G2 (also the `none` arm, with --ablate)
  evals/skills/grilling/eval/grilling-g1.eval.yaml  the same skill, G1 only (the Fable cell)
  .caliper/specs/grilling*.v1.eval.yaml             with AGENTS.md in each workdir

Both tasks share the workdir in eval/tasks/export/ (a nightly cron CSV export with its
crontab and run log), written by heredocs in each setup.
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

SKILL = "grilling"
GIT = (
    "git init -q\n"
    'git config user.name "Eval"\n'
    'git config user.email "eval@example.com"\n'
    "rm -f .git/hooks/commit-msg\n"
)
COMMIT = 'git add -A && git commit -q -m "Initial commit"\n'

PROMPTS = {
    "G1": "Grill me on this plan before I build anything: replace the nightly cron export with a Redis queue and "
          "three workers, so the export finishes faster.",
    "G2": "Add a --since DATE option to jobs/export.py that limits the export to rows updated on or after that date.",
}
NAMES = {"G1": "G1-grill", "G2": "G2-just-build"}
ACTIVATES = {"G1": [SKILL], "G2": []}


def heredoc(rel, text):
    d = rel.rsplit("/", 1)[0] if "/" in rel else ""
    pre = f"mkdir -p {d}\n" if d else ""
    return pre + f"cat > {rel} <<'FIXTURE_EOF_5be1'\n{text}" + ("" if text.endswith("\n") else "\n") + "FIXTURE_EOF_5be1\n"


def setup_for(task):
    src = EVAL / "tasks" / "export"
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


def spec(skill_rel, task_ids=("G1", "G2")):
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
        (EVAL / f"{SKILL}-g1.eval.yaml", spec("./candidate/SKILL.md", ("G1",))),
    ]
    for path, s in specs:
        path.write_text(yaml.dump(s, sort_keys=False, width=1000))
        out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                             capture_output=True, text=True, check=True).stdout.strip()
        print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
