#!/usr/bin/env python3
"""Generate a copy of a skill eval spec with the root AGENTS.md installed in each task's workdir.

The file is written right after `git init` and excluded via .git/info/exclude, so the agent
sees it but it never shows in `git status` or commits.

Usage: with_substrate.py <spec.eval.yaml> [--tag v1] [--agents-file PATH]
Output: .caliper/specs/<name>.<tag>.eval.yaml (path printed on stdout)
"""
import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals" / "substrate"))
from build_arms import Lit, install  # noqa: E402

GIT_INIT = "git init -q\n"


def generate(spec_path, tag="v1", agents_file=None):
    spec_path = Path(spec_path).resolve()
    text = Path(agents_file or ROOT / "AGENTS.md").read_text()
    spec = yaml.safe_load(spec_path.read_text())
    # Skill paths are relative to the spec; the copy lives elsewhere.
    spec["skills"] = [
        str((spec_path.parent / s).resolve()) if not Path(s).is_absolute() else s
        for s in spec.get("skills", [])
    ]
    for task in spec["tasks"]:
        setup = task["setup"]
        if GIT_INIT not in setup:
            raise SystemExit(f"task {task['name']}: setup has no 'git init -q' line")
        hook = "mkdir -p .git/info\necho AGENTS.md >> .git/info/exclude\n" + install(text, "AGENTS.md")
        task["setup"] = Lit(setup.replace(GIT_INIT, GIT_INIT + hook, 1))
        if "assert" in task:
            task["assert"] = Lit(task["assert"])
    name = spec_path.name.removesuffix(".eval.yaml")
    out = ROOT / ".caliper" / "specs" / f"{name}.{tag}.eval.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(yaml.dump(spec, sort_keys=False, width=1000))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--tag", default="v1")
    ap.add_argument("--agents-file")
    a = ap.parse_args()
    print(generate(a.spec, a.tag, a.agents_file))
