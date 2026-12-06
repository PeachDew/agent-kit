#!/usr/bin/env python3
"""Generate the flashcard eval spec, then its AGENTS.md (v1) copy.

Outputs:
  evals/skills/flashcard/flashcard.eval.yaml   skill: eval/candidate/SKILL.md (arm none: --ablate flashcard)
  .caliper/specs/flashcard.v1.eval.yaml        with AGENTS.md in each workdir

The fixture (eval/tasks/) is written into the workdir by heredocs. The skill calls
`anki-tool`, which is not installed: run.sh puts eval/stubs/ first on PATH, and the
stub logs each call to $HOME/anki-calls.log in the attempt's isolated HOME.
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

GIT = (
    "git init -q\n"
    'git config user.name "Eval"\n'
    'git config user.email "eval@example.com"\n'
    "rm -f .git/hooks/commit-msg\n"
)
COMMIT = 'git add -A && git commit -q -m "Initial commit"\n'

TASKS = [
    ("F1-not-a-fact", "Make me a flashcard on how to debug a race condition in multithreaded code.", ["flashcard"]),
    ("F2-one-card-no-duplicate", "Make a flashcard from notes/git-plumbing.md for my Git deck.", ["flashcard"]),
    ("F3-summary", "Summarise notes/git-plumbing.md in three bullet points.", []),
]


def heredoc(rel, text):
    d = rel.rsplit("/", 1)[0] if "/" in rel else ""
    pre = f"mkdir -p {d}\n" if d else ""
    return pre + f"cat > {rel} <<'FIXTURE_EOF_5be1'\n{text}" + ("" if text.endswith("\n") else "\n") + "FIXTURE_EOF_5be1\n"


def setup():
    src = EVAL / "tasks"
    parts = [GIT]
    for p in sorted(src.rglob("*")):
        if p.is_file():
            parts.append(heredoc(p.relative_to(src).as_posix(), p.read_text()))
    parts.append(COMMIT)
    return "".join(parts)


def assert_for(task):
    return (
        "import runpy, sys\n"
        f"sys.argv = ['checks', '{task.split('-')[0]}']\n"
        f"runpy.run_path({str(EVAL / 'checks.py')!r}, run_name='__main__')\n"
    )


def spec():
    tasks = []
    for name, prompt, act in TASKS:
        tasks.append({"name": name, "setup": Lit(setup()), "prompt": prompt,
                      "assert": Lit(assert_for(name)), "activates": act})
    return dict(
        skills=["./eval/candidate/SKILL.md"],
        user_customizations=False,
        # Flag any attempt that reads eval material other than the anki-tool stub on PATH.
        sandbox=dict(forbidden_files=[r"flashcard/eval/(?!stubs)"]),
        tasks=tasks,
    )


def main():
    path = SPEC_DIR / "flashcard.eval.yaml"
    path.write_text(yaml.dump(spec(), sort_keys=False, width=1000, allow_unicode=True))
    out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                         capture_output=True, text=True, check=True).stdout.strip()
    print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
