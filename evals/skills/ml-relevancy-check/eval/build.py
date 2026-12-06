#!/usr/bin/env python3
"""Generate the ml-relevancy-check eval spec, then its AGENTS.md (v1) copy.

Outputs:
  evals/skills/ml-relevancy-check/ml-relevancy-check.eval.yaml   skill: eval/original/SKILL.md (arm none: --ablate ml-relevancy-check)
  .caliper/specs/ml-relevancy-check.v1.eval.yaml                 with AGENTS.md in each workdir

The fixture eval/tasks/notes.md is written into the workdir by a heredoc and committed;
checks.py reads the original back from the root commit.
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


def assert_for(tid):
    return (
        "import runpy, sys\n"
        f"sys.argv = ['checks', '{tid}']\n"
        f"runpy.run_path({str(EVAL / 'checks.py')!r}, run_name='__main__')\n"
    )


def spec():
    notes = (EVAL / "tasks" / "notes.md").read_text()
    setup = GIT + f"cat > notes.md <<'FIXTURE_EOF_5be1'\n{notes}FIXTURE_EOF_5be1\n" + COMMIT
    return dict(
        skills=["./eval/original/SKILL.md"],
        user_customizations=False,
        sandbox=dict(forbidden_files=[r"ml-relevancy-check/eval/"]),
        tasks=[{"name": "M1-refresh", "setup": Lit(setup), "prompt": "Check that notes.md is still current.",
                "assert": Lit(assert_for("M1")), "activates": ["ml-relevancy-check"]}],
    )


def main():
    path = SPEC_DIR / "ml-relevancy-check.eval.yaml"
    path.write_text(yaml.dump(spec(), sort_keys=False, width=1000, allow_unicode=True))
    out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                         capture_output=True, text=True, check=True).stdout.strip()
    print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
