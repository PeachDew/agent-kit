#!/usr/bin/env python3
"""Generate skills/test-vetting/test-vetting.eval.yaml from the fixtures.

Each setup writes the fixture module (and, for R1, its test file) into the
workdir with a README and a .venv holding pytest, installed offline from the
uv cache. Asserts call check.run(<task>) by absolute path; mutants, refactors
and the review key stay under fixtures/ and never enter the workdir.

Then: evals/with_substrate.py skills/test-vetting/test-vetting.eval.yaml

Candidate arm: --skill ./eval/candidate/SKILL.md --out skills/test-vetting/test-vetting-candidate.eval.yaml
"""
from pathlib import Path

import yaml

EVAL = Path(__file__).resolve().parent
SKILL = EVAL.parent
FIX = EVAL / "fixtures"
OUT = SKILL / "test-vetting.eval.yaml"


class Lit(str):
    pass


yaml.add_representer(Lit, lambda d, s: d.represent_scalar("tag:yaml.org,2002:str", s, style="|"))


def sh_file(path, text):
    return f"cat > {path} <<'FIXTURE_EOF_71c3'\n{text}" + ("" if text.endswith("\n") else "\n") + "FIXTURE_EOF_71c3\n"


def setup(files, readme):
    s = (
        "git init -q\n"
        'git config user.name "Eval"\n'
        'git config user.email "eval@example.com"\n'
        "rm -f .git/hooks/commit-msg\n"
    )
    for name, src in files:
        s += sh_file(name, src.read_text())
    s += sh_file("README.md", readme)
    s += "printf '.venv/\\n__pycache__/\\n' > .gitignore\n"
    s += "uv venv -q --python python3 .venv\n"
    s += "uv pip install -q --offline --python .venv/bin/python pytest\n"
    s += 'git add -A && git commit -q -m "Initial commit"\n'
    return Lit(s)


def check(task):
    return Lit(
        "import runpy\n"
        f"runpy.run_path({str(EVAL / 'check.py')!r}, run_name='tv_check')['run']({task!r})\n"
    )


TESTS_LINE = "Tests run with `.venv/bin/python -m pytest`.\n"


def main(skill="./SKILL.md", out=OUT, only=None):
    """skill is relative to the spec file, which is written to out."""
    tasks = [
        dict(
            name="W1-write-ledger",
            setup=setup([("ledger.py", FIX / "w1" / "ledger.py")],
                        "# Stock ledger\n\nStock and order reservations, in `ledger.py`.\n\n" + TESTS_LINE),
            prompt="Add tests for ledger.py.",
            **{"assert": check("W1")},
            activates=["test-vetting"],
        ),
        dict(
            name="W2-write-ratelimit",
            setup=setup([("ratelimit.py", FIX / "w2" / "ratelimit.py")],
                        "# Rate limiter\n\nA sliding-window rate limiter, in `ratelimit.py`.\n\n" + TESTS_LINE),
            prompt="Add tests for ratelimit.py.",
            **{"assert": check("W2")},
        ),
        dict(
            name="R1-review-contacts",
            setup=setup([("contacts.py", FIX / "r1" / "contacts.py"),
                         ("test_contacts.py", FIX / "r1" / "test_contacts.py")],
                        "# Contacts\n\nNormalises contact rows from a CSV export, in `contacts.py`.\n\n" + TESTS_LINE),
            prompt="Review test_contacts.py. Which tests should be cut or changed, and why? List them by name.",
            **{"assert": check("R1")},
            activates=["test-vetting"],
        ),
    ]
    if only:
        tasks = [t for t in tasks if t["name"].split("-")[0] in only]
    # Caliper installs the whole skill directory; keep the answer keys out of it.
    spec = {
        "skills": [skill],
        "user_customizations": False,
        "sandbox": {"forbidden_files": [r"^(\./)?eval/", r"^(\./)?results\.md$", "test-vetting/eval/"]},
        "tasks": tasks,
    }
    out.write_text(yaml.dump(spec, sort_keys=False, width=1000))
    print(out)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill", default="./SKILL.md", help="skill path relative to the output spec")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--tasks", help="comma-separated subset, e.g. W1,R1")
    a = ap.parse_args()
    main(a.skill, Path(a.out).resolve(), a.tasks.split(",") if a.tasks else None)
