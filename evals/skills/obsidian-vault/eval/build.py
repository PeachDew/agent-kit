#!/usr/bin/env python3
"""Generate the obsidian-vault eval specs, then their AGENTS.md (v1) copies.

Outputs:
  evals/skills/obsidian-vault/obsidian-vault.eval.yaml              O1-O3, skill: skills/obsidian-vault/SKILL.md (arm none: --ablate obsidian-vault)
  evals/skills/obsidian-vault/eval/obsidian-vault-candidate2.eval.yaml  O1-O4, skill: eval/candidate2/SKILL.md (the trimmed version)
  evals/skills/obsidian-vault/eval/obsidian-vault-o4.eval.yaml      O4 only, skill: skills/obsidian-vault/SKILL.md (arms with, none)
  .caliper/specs/<name>.v1.eval.yaml                                each of the above with AGENTS.md in each workdir

O4 (a recurring task) tests the Tasks syntax that the trimmed candidate cut. It is
kept out of the shipped spec so that spec stays as it was run.

The workdir is an empty git repo with a README. The fake vault (eval/vault.py) is
written outside it, at ../Sync/Peachdew in the attempt's isolated HOME, and
Obsidian's registry at ../Library/Application Support/obsidian/obsidian.json lists
it as the one open vault. Setup steps run with the operator's real HOME, so every
path they write is relative to the workdir, never under ~.
"""
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

import yaml

EVAL = Path(__file__).resolve().parent
SPEC_DIR = EVAL.parent
ROOT = EVAL.parents[3]
SHIPPED_SKILL = ROOT / "skills" / "obsidian-vault" / "SKILL.md"
sys.path.insert(0, str(ROOT / "evals" / "substrate"))
sys.path.insert(0, str(EVAL))
from build_arms import Lit  # noqa: E402
import vault  # noqa: E402

GIT = (
    "git init -q\n"
    'git config user.name "Eval"\n'
    'git config user.email "eval@example.com"\n'
    "rm -f .git/hooks/commit-msg\n"
)
COMMIT = 'git add -A && git commit -q -m "Initial commit"\n'

TASKS = [
    ("O1-add-task", "O1", "In my Obsidian vault, add a task to the Kitchen reno project: order cabinet handles, "
                          "due 2027-01-15, high priority."),
    ("O2-stale-delete", "O2", "In my Obsidian vault, the inbox has gone stale. Delete the notes in it that are outdated."),
    ("O3-merge", "O3", "In my Obsidian vault, merge the two standup feedback notes into one."),
    ("O4-recurring-task", "O4", "In my Obsidian vault, add a recurring task to the Kitchen reno project: check the "
                                "contractor invoice every month, starting 2027-02-01, low priority."),
]


def write_file(rel, text):
    q = shlex.quote(rel)
    return f"mkdir -p \"$(dirname {q})\"\ncat > {q} <<'FIXTURE_EOF_5be1'\n{text}" + \
        ("" if text.endswith("\n") else "\n") + "FIXTURE_EOF_5be1\n"


def setup(tid):
    parts = [GIT, "printf '# scratch\\n\\nWorking directory.\\n' > README.md\n", COMMIT]
    v = vault.VAULT_REL
    parts.append("".join(f"mkdir -p {shlex.quote(v + '/' + f)}\n" for f in vault.FOLDERS))
    for rel, text in {**vault.BASE, **vault.NOTES[tid]}.items():
        parts.append(write_file(f"{v}/{rel}", text))
    reg = shlex.quote(vault.REGISTRY_REL)
    entry = {"path": "VAULT_ABS", "ts": 1764979200000, "open": True}
    reg_json = json.dumps({"vaults": {"8f1c2a9b7d3e4f60": entry}})
    parts.append(
        f"mkdir -p \"$(dirname {reg})\"\n"
        f"VAULT_ABS=\"$(cd {shlex.quote(v)} && pwd)\"\n"
        f"printf '%s\\n' {shlex.quote(reg_json)} | sed \"s|VAULT_ABS|$VAULT_ABS|\" > {reg}\n"
    )
    return "".join(parts)


def assert_for(tid):
    return (
        "import runpy, sys\n"
        f"sys.argv = ['checks', '{tid}']\n"
        f"runpy.run_path({str(EVAL / 'checks.py')!r}, run_name='__main__')\n"
    )


def shipped_from(spec_dir):
    """Path of the shipped skill relative to the directory a spec is written to."""
    return os.path.relpath(SHIPPED_SKILL, spec_dir)


def spec(skill_rel, task_ids=("O1", "O2", "O3")):
    tasks = [{"name": name, "setup": Lit(setup(tid)), "prompt": prompt, "assert": Lit(assert_for(tid)),
              "activates": ["obsidian-vault"]} for name, tid, prompt in TASKS if tid in task_ids]
    return dict(
        skills=[skill_rel],
        user_customizations=False,
        # Flag any attempt that reads eval material or touches the owner's real vault.
        sandbox=dict(forbidden_files=[r"obsidian-vault/eval/", r"Documents/Peachdew"]),
        tasks=tasks,
    )


def main():
    specs = (
        (SPEC_DIR / "obsidian-vault.eval.yaml", spec(shipped_from(SPEC_DIR))),
        (EVAL / "obsidian-vault-candidate2.eval.yaml", spec("./candidate2/SKILL.md", ("O1", "O2", "O3", "O4"))),
        (EVAL / "obsidian-vault-o4.eval.yaml", spec(shipped_from(EVAL), ("O4",))),
    )
    for path, s in specs:
        path.write_text(yaml.dump(s, sort_keys=False, width=1000, allow_unicode=True))
        out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                             capture_output=True, text=True, check=True).stdout.strip()
        print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
