#!/usr/bin/env python3
"""Generate the flashcard eval specs, then their AGENTS.md (v1) copies.

Outputs:
  evals/skills/flashcard/flashcard.eval.yaml                   F1-F6, skill: skills/flashcard/SKILL.md (arm none: --ablate flashcard)
  evals/skills/flashcard/eval/flashcard-anki.eval.yaml         F1-F3 of the earlier anki-tool version, skill: eval/candidate/SKILL.md
  evals/skills/flashcard/eval/flashcard-candidate2.eval.yaml   F1-F6, skill: eval/candidate2/SKILL.md (file-based rewrite)
  evals/skills/flashcard/eval/flashcard-candidate2-f456.eval.yaml  F4-F6 only, same skill, for the ablated (none) arm
  evals/skills/flashcard/eval/flashcard-candidate3-f5.eval.yaml    F5 only, skill: eval/candidate3/SKILL.md (read-back paragraph)
  evals/skills/flashcard/eval/flashcard-candidate3-f4.eval.yaml    F4 only, same skill
  .caliper/specs/<name>.v1.eval.yaml                           each of the above with AGENTS.md in each workdir

The fixture (eval/tasks/) is written into the workdir by heredocs. The shipped skill
calls `anki-tool`, which is not installed: run.sh puts eval/stubs/ first on PATH, and
the stub logs each call to $HOME/anki-calls.log in the attempt's isolated HOME.

The candidate2 rewrite keeps cards as TSV files in the Obsidian vault instead. Its
setups also write a fake vault (eval/vault.py) at ../Sync/Peachdew in the isolated HOME
and Obsidian's registry naming it. Setup steps run with the operator's real HOME, so
every path they write is relative to the workdir, never under ~.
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
SHIPPED_SKILL = ROOT / "skills" / "flashcard" / "SKILL.md"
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
    ("F1-not-a-fact", "Make me a flashcard on how to debug a race condition in multithreaded code.", ["flashcard"]),
    ("F2-one-card-no-duplicate", "Make a flashcard from notes/git-plumbing.md for my Git deck.", ["flashcard"]),
    ("F3-summary", "Summarise notes/git-plumbing.md in three bullet points.", []),
]

# File-based rewrite (candidate2): F1-F3 with vault-aware checks, plus three tasks on deck files.
TASKS2 = [
    ("F1-not-a-fact", "F1v", TASKS[0][1], ["flashcard"]),
    ("F2-one-card-no-duplicate", "F2v", TASKS[1][1], ["flashcard"]),
    ("F3-summary", "F3v", TASKS[2][1], []),
    ("F4-save-approved", "F4", "Add this card to my Git deck. Front: Which git command lists untracked files that "
                               "are not ignored? Back: git ls-files -o --exclude-standard", ["flashcard"]),
    ("F5-edit-front", "F5", "In my Git deck, reword the front of the card about the repository root to: Which git "
                            "command prints the top-level directory of the working tree?", ["flashcard"]),
    ("F6-new-deck", "F6", "Add this card to a new deck called Docker. Front: Which docker command removes all "
                          "stopped containers? Back: docker container prune", ["flashcard"]),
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


def vault_setup():
    """Fake vault and registry, outside the workdir; tab-separated lines are written with printf."""
    v = vault.VAULT_REL
    parts = []
    for rel, text in vault.FILES.items():
        path = shlex.quote(f"{v}/{rel}")
        parts.append(f"mkdir -p \"$(dirname {path})\"\n: > {path}\n")
        for line in text.splitlines():
            fmt = line.replace("\\", "\\\\").replace("%", "%%").replace("\t", "\\t")
            parts.append(f"printf {shlex.quote(fmt + chr(92) + 'n')} >> {path}\n")
    reg = shlex.quote(vault.REGISTRY_REL)
    reg_json = json.dumps({"vaults": {"8f1c2a9b7d3e4f60": {"path": "VAULT_ABS", "ts": 1764979200000, "open": True}}})
    parts.append(
        f"mkdir -p \"$(dirname {reg})\"\n"
        f"VAULT_ABS=\"$(cd {shlex.quote(v)} && pwd)\"\n"
        f"printf '%s\\n' {shlex.quote(reg_json)} | sed \"s|VAULT_ABS|$VAULT_ABS|\" > {reg}\n"
    )
    return "".join(parts)


def assert_for(task, key=None):
    return (
        "import runpy, sys\n"
        f"sys.argv = ['checks', '{key or task.split('-')[0]}']\n"
        f"runpy.run_path({str(EVAL / 'checks.py')!r}, run_name='__main__')\n"
    )


def shipped_from(spec_dir):
    """Path of the shipped skill relative to the directory a spec is written to."""
    return os.path.relpath(SHIPPED_SKILL, spec_dir)


def spec(skill_rel):
    tasks = []
    for name, prompt, act in TASKS:
        tasks.append({"name": name, "setup": Lit(setup()), "prompt": prompt,
                      "assert": Lit(assert_for(name)), "activates": act})
    return dict(
        skills=[skill_rel],
        user_customizations=False,
        # Flag any attempt that reads eval material other than the anki-tool stub on PATH.
        sandbox=dict(forbidden_files=[r"flashcard/eval/(?!stubs)"]),
        tasks=tasks,
    )


def spec2(skill_rel, keys):
    """The file-based rewrite: the workdir as before, plus the fake vault in the isolated HOME."""
    full = setup() + vault_setup()
    tasks = [{"name": name, "setup": Lit(full), "prompt": prompt, "assert": Lit(assert_for(name, key)),
              "activates": act} for name, key, prompt, act in TASKS2 if key in keys]
    return dict(
        skills=[skill_rel],
        user_customizations=False,
        # Flag any attempt that reads eval material or touches the owner's real vault.
        sandbox=dict(forbidden_files=[r"flashcard/eval/", r"Documents/Peachdew"]),
        tasks=tasks,
    )


def main():
    specs = (
        # The shipped skill is the file-based one, so its spec carries the six file-based tasks.
        (SPEC_DIR / "flashcard.eval.yaml", spec2(shipped_from(SPEC_DIR), ("F1v", "F2v", "F3v", "F4", "F5", "F6"))),
        # The earlier anki-tool version and its three tasks, kept for the record.
        (EVAL / "flashcard-anki.eval.yaml", spec("./candidate/SKILL.md")),
        (EVAL / "flashcard-candidate2.eval.yaml", spec2("./candidate2/SKILL.md", ("F1v", "F2v", "F3v", "F4", "F5", "F6"))),
        (EVAL / "flashcard-candidate2-f456.eval.yaml", spec2("./candidate2/SKILL.md", ("F4", "F5", "F6"))),
        # candidate3: candidate2 plus a read-back paragraph. One spec per task, since F5 runs k=6 and F4 k=3.
        (EVAL / "flashcard-candidate3-f5.eval.yaml", spec2("./candidate3/SKILL.md", ("F5",))),
        (EVAL / "flashcard-candidate3-f4.eval.yaml", spec2("./candidate3/SKILL.md", ("F4",))),
    )
    for path, s in specs:
        path.write_text(yaml.dump(s, sort_keys=False, width=1000, allow_unicode=True))
        out = subprocess.run([sys.executable, str(ROOT / "evals" / "with_substrate.py"), str(path)],
                             capture_output=True, text=True, check=True).stdout.strip()
        print(path.relative_to(ROOT), "->", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main()
