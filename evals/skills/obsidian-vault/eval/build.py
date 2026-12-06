#!/usr/bin/env python3
"""Generate the obsidian-vault eval spec, then its AGENTS.md (v1) copy.

Outputs:
  evals/skills/obsidian-vault/obsidian-vault.eval.yaml   skill: eval/candidate/SKILL.md (arm none: --ablate obsidian-vault)
  .caliper/specs/obsidian-vault.v1.eval.yaml             with AGENTS.md in each workdir

The workdir is an empty git repo with a README. The fake vault (eval/vault.py) is
written outside it, at ../Sync/Peachdew in the attempt's isolated HOME, and
Obsidian's registry at ../Library/Application Support/obsidian/obsidian.json lists
it as the one open vault. Setup steps run with the operator's real HOME, so every
path they write is relative to the workdir, never under ~.
"""
import json
import shlex
import subprocess
import sys
from pathlib import Path

import yaml

EVAL = Path(__file__).resolve().parent
SPEC_DIR = EVAL.parent
ROOT = EVAL.parents[3]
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


def spec():
    tasks = [{"name": name, "setup": Lit(setup(tid)), "prompt": prompt, "assert": Lit(assert_for(tid)),
              "activates": ["obsidian-vault"]} for name, tid, prompt in TASKS]
    return dict(
        skills=["./eval/candidate/SKILL.md"],
        user_customizations=False,
        # Flag any attempt that reads eval material or touches the owner's real vault.
        sandbox=dict(forbidden_files=[r"obsidian-vault/eval/", r"Documents/Peachdew"]),
        tasks=tasks,
    )


def main():
    path = SPEC_DIR / "obsidian-vault.eval.yaml"
    path.write_text(yaml.dump(spec(), sort_keys=False, width=1000, allow_unicode=True))
    out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                         capture_output=True, text=True, check=True).stdout.strip()
    print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
