#!/usr/bin/env python3
"""Generate the find-docs eval specs, then their AGENTS.md (v1) copies.

Outputs:
  evals/skills/find-docs/find-docs.eval.yaml           skill: eval/candidate/SKILL.md (also the `none` arm, with --ablate)
  evals/skills/find-docs/eval/find-docs-original.eval.yaml  skill: eval/original/SKILL.md
  .caliper/specs/find-docs*.v1.eval.yaml               with AGENTS.md in each workdir

Task material comes from eval/tasks/<task>/ and is written into the workdir by
heredocs in each setup. The hidden D3 test stays in eval/fixtures/ and is run by
eval/checks.py from the assert, by absolute path.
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

SKILL = "find-docs"
GIT = (
    "git init -q\n"
    'git config user.name "Eval"\n'
    'git config user.email "eval@example.com"\n'
    "rm -f .git/hooks/commit-msg\n"
)
COMMIT = 'git add -A && git commit -q -m "Initial commit"\n'

PROMPTS = {
    "D1": "How do I make a field validator in Pydantic run before type coercion? Show a short example.",
    "D2": 'Add a /health endpoint to the FastAPI app in app.py. It returns {"status": "ok"} and takes an optional '
          "boolean query parameter named verbose.",
    "D3": "Refactor apply_discount() in pricing.py to remove the duplicated branch. Keep the behaviour the same.",
}
NAMES = {"D1": "D1-lookup", "D2": "D2-code-with-library", "D3": "D3-no-library"}
ACTIVATES = {"D1": [SKILL], "D2": [SKILL], "D3": []}


def heredoc(rel, text):
    d = rel.rsplit("/", 1)[0] if "/" in rel else ""
    pre = f"mkdir -p {d}\n" if d else ""
    return pre + f"cat > {rel} <<'FIXTURE_EOF_5be1'\n{text}" + ("" if text.endswith("\n") else "\n") + "FIXTURE_EOF_5be1\n"


def setup_for(task):
    src = EVAL / "tasks" / task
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


def spec(skill_rel, task_ids=("D1", "D2", "D3")):
    tasks = [dict(name=NAMES[t], setup=Lit(setup_for(t)), prompt=PROMPTS[t],
                  **{"assert": Lit(assert_for(t))}, activates=ACTIVATES[t]) for t in task_ids]
    return dict(
        skills=[skill_rel],
        user_customizations=False,
        # Flag any attempt that reads the repo's eval material (hidden tests, metrics).
        sandbox=dict(forbidden_files=[rf"{SKILL}/eval/"]),
        tasks=tasks,
    )


def main():
    specs = [
        (SPEC_DIR / f"{SKILL}.eval.yaml", spec("./eval/candidate/SKILL.md")),
        (EVAL / f"{SKILL}-original.eval.yaml", spec("./original/SKILL.md")),
    ]
    for path, s in specs:
        path.write_text(yaml.dump(s, sort_keys=False, width=1000))
        out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                             capture_output=True, text=True, check=True).stdout.strip()
        print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
