#!/usr/bin/env python3
"""Generate the find-docs eval specs, then their AGENTS.md (v1) copies.

Outputs:
  evals/skills/find-docs/find-docs.eval.yaml           skill: the shipped skills/find-docs/SKILL.md (also the `none` arm, with --ablate)
  evals/skills/find-docs/eval/find-docs-original.eval.yaml  skill: eval/original/SKILL.md
  .caliper/specs/find-docs*.v1.eval.yaml               with AGENTS.md in each workdir

With the argument `policy`, writes only the lookup-policy follow-up instead:
  evals/skills/find-docs/eval/find-docs-policy.eval.yaml   skill: eval/candidate2/SKILL.md, tasks V1 V2 V3
  .caliper/specs/find-docs-policy.v1.eval.yaml             with AGENTS.md
  .caliper/specs/find-docs-policy.v1docs.eval.yaml         with eval/agents-with-docs-line.md as AGENTS.md

With the argument `asked`, writes only the explicit-request cell:
  evals/skills/find-docs/eval/find-docs-asked.eval.yaml    skill: eval/candidate2/SKILL.md, task E1
  .caliper/specs/find-docs-asked.v1.eval.yaml              with AGENTS.md

Task material comes from eval/tasks/<task>/ and is written into the workdir by
heredocs in each setup. The hidden D3 test stays in eval/fixtures/ and is run by
eval/checks.py from the assert, by absolute path.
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

SKILL = "find-docs"
# The skill later shipped as skills/context7-docs; this record measures the versions named find-docs.
SHIPPED_SKILL = EVAL / "candidate" / "SKILL.md"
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

# Lookup-policy follow-up. V3 repeats D1 (same workdir and prompt); loading is optional there, so no expectation.
PROMPTS.update({
    "V1": "I'm upgrading this project from Pydantic 1.10 to the latest 2.x release. Update models.py for it and "
          "tell me what else in the upgrade I should watch for.",
    "V2": "db.py crashes with the error in error.log since we bumped SQLAlchemy. Fix it.",
    "V3": PROMPTS["D1"],
})
NAMES.update({"V1": "V1-migration", "V2": "V2-library-error", "V3": "V3-familiar"})
ACTIVATES.update({"V1": [SKILL], "V2": [SKILL], "V3": None})
# Explicit request: the D1 workdir, with the user asking for the docs to be checked.
PROMPTS["E1"] = ("Check the current Pydantic docs and tell me how to make a field validator run before type coercion. "
                 "Show a short example.")
NAMES["E1"] = "E1-asked"
ACTIVATES["E1"] = [SKILL]
TASK_DIR = {"V3": "D1", "E1": "D1"}
AGENTS_DOCS_LINE = EVAL / "agents-with-docs-line.md"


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


def spec(skill_rel, task_ids=("D1", "D2", "D3")):
    tasks = []
    for t in task_ids:
        task = dict(name=NAMES[t], setup=Lit(setup_for(t)), prompt=PROMPTS[t], **{"assert": Lit(assert_for(t))})
        if ACTIVATES[t] is not None:
            task["activates"] = ACTIVATES[t]
        tasks.append(task)
    return dict(
        skills=[skill_rel],
        user_customizations=False,
        # Flag any attempt that reads the repo's eval material (hidden tests, metrics).
        sandbox=dict(forbidden_files=[rf"{SKILL}/eval/"]),
        tasks=tasks,
    )


def substrate(path, *extra):
    out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path), *extra],
                         capture_output=True, text=True, check=True).stdout.strip()
    print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


def policy():
    path = EVAL / f"{SKILL}-policy.eval.yaml"
    path.write_text(yaml.dump(spec("./candidate2/SKILL.md", ("V1", "V2", "V3")), sort_keys=False, width=1000))
    substrate(path)
    substrate(path, "--tag", "v1docs", "--agents-file", str(AGENTS_DOCS_LINE))


def asked():
    path = EVAL / f"{SKILL}-asked.eval.yaml"
    path.write_text(yaml.dump(spec("./candidate2/SKILL.md", ("E1",)), sort_keys=False, width=1000))
    substrate(path)


def main():
    if sys.argv[1:] == ["policy"]:
        return policy()
    if sys.argv[1:] == ["asked"]:
        return asked()
    specs = [
        (SPEC_DIR / f"{SKILL}.eval.yaml", spec(os.path.relpath(SHIPPED_SKILL, SPEC_DIR))),
        (EVAL / f"{SKILL}-original.eval.yaml", spec("./original/SKILL.md")),
    ]
    for path, s in specs:
        path.write_text(yaml.dump(s, sort_keys=False, width=1000))
        out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                             capture_output=True, text=True, check=True).stdout.strip()
        print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
