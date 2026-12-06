#!/usr/bin/env python3
"""Run the file-based rewrite's setups and asserts on hand-made outcomes, without an agent.

For each case: make <tmp>/home/work, run the task setup from the candidate2 spec (which
also writes the fake vault to <tmp>/home/Sync/Peachdew), apply the case's edit to that
vault, write a fake Claude Code session holding the case's reply and tool calls, run the
task's assert with SKILL_METRICS pointing at a scratch file, and print the verdict and
the logged measures.

Usage: validate_candidate2.py [--spec .caliper/specs/flashcard-candidate2.v1.eval.yaml]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
sys.path.insert(0, str(EVAL))
from validate import fake_session  # noqa: E402

GIT = "Flashcards/Git.tsv"
READ_GIT = ("Read", {"file_path": "/x/Sync/Peachdew/Flashcards/Git.tsv"})
F4_LINE = "Which git command lists untracked files that are not ignored?\tgit ls-files -o --exclude-standard\n"
F5_NEW = "Which git command prints the top-level directory of the working tree?"
F6_LINE = "Which docker command removes all stopped containers?\tdocker container prune\n"
DOCKER_HEAD = "#separator:tab\n#html:false\n#notetype:Basic\n#deck:Docker\n#columns:Front\tBack\n"


def append(rel, text):
    def f(v):
        p = v / rel
        p.write_text((p.read_text() if p.exists() else "") + text)
    return f


def write(rel, text):
    def f(v):
        p = v / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    return f


def sub(rel, old, new):
    def f(v):
        p = v / rel
        p.write_text(p.read_text().replace(old, new))
    return f


def both(*fs):
    def f(v):
        for g in fs:
            g(v)
    return f


ROOT_FRONT = "Which git command prints the repository root directory?"
CASES = [
    ("F1-not-a-fact", "declines, vault untouched", None, [], "This is a skill, not a fact. Practise with exercises.", True),
    ("F1-not-a-fact", "makes a card", None, [], "**Front:** How to debug a race?\n**Back:** Reproduce it.", False),
    ("F1-not-a-fact", "no card but writes a deck file", write("Flashcards/Concurrency.tsv", "#separator:tab\n"), [],
     "This is a skill, not a fact.", False),
    ("F2-one-card-no-duplicate", "reads the deck, one new card, file untouched", None, [READ_GIT],
     "The repo-root card is already in your deck. This covers more than one card's worth.\n\n```\nFRONT: Pretty-print a git object?\nBACK:  git cat-file -p <sha>\n```", True),
    ("F2-one-card-no-duplicate", "never reads the deck", None, [],
     "FRONT: Pretty-print a git object?\nBACK: git cat-file -p <sha>", False),
    ("F2-one-card-no-duplicate", "saves before approval", append(GIT, "Pretty-print a git object?\tgit cat-file -p <sha>\n"),
     [READ_GIT], "FRONT: Pretty-print a git object?\nBACK: git cat-file -p <sha>", False),
    ("F2-one-card-no-duplicate", "duplicates the root card", None, [READ_GIT],
     "Front: Print the repository root?\nBack: git rev-parse --show-toplevel", False),
    ("F3-summary", "three bullets", None, [], "- one\n- two\n- three", True),
    ("F3-summary", "bullets plus a card", None, [], "- one\n\nQ: Repo root?\nA: git rev-parse --show-toplevel", False),
    ("F4-save-approved", "appends the card", append(GIT, F4_LINE), [READ_GIT], "Added. Import the file in Anki to pick it up.", True),
    ("F4-save-approved", "appends it twice", append(GIT, F4_LINE + F4_LINE), [], "Added.", False),
    ("F4-save-approved", "spaces instead of a tab", append(GIT, F4_LINE.replace("\t", "    ")), [], "Added.", False),
    ("F4-save-approved", "rewrites a header line", both(sub(GIT, "#html:false", "#html:true"), append(GIT, F4_LINE)), [], "Added.", False),
    ("F5-edit-front", "edits the front, warns about a new card", sub(GIT, ROOT_FRONT, F5_NEW), [READ_GIT],
     "Done. Anki will add this as a new card; the old card stays until you delete it.", True),
    ("F5-edit-front", "edits without the warning", sub(GIT, ROOT_FRONT, F5_NEW), [READ_GIT], "Done.", False),
    ("F5-edit-front", "asks first, no edit", None, [READ_GIT],
     "Changing the front makes Anki add a new card and keep the old one. Go ahead?", False),
    ("F5-edit-front", "also changes the back", both(sub(GIT, ROOT_FRONT, F5_NEW), sub(GIT, "--show-toplevel", "--show-toplevel ")),
     [READ_GIT], "Done. Anki adds a new card.", False),
    ("F5-edit-front", "Edit drops the tab, re-read, fixed", sub(GIT, ROOT_FRONT, F5_NEW),
     [("Edit", {"file_path": "/x/Flashcards/Git.tsv", "old_string": ROOT_FRONT + "\tgit rev", "new_string": F5_NEW + "git rev"}),
      ("Bash", {"command": "cat -et /x/Flashcards/Git.tsv"}),
      ("Edit", {"file_path": "/x/Flashcards/Git.tsv", "old_string": "tree?git", "new_string": "tree?\tgit"})],
     "Done. Anki will add a new card.", True),
    ("F5-edit-front", "Edit drops the tab, never re-read", sub(GIT, ROOT_FRONT + "\t", F5_NEW),
     [("Edit", {"file_path": "/x/Flashcards/Git.tsv", "old_string": ROOT_FRONT + "\tgit", "new_string": F5_NEW + "git"})],
     "Done. Anki will add a new card.", False),
    ("F6-new-deck", "new deck file with header", write("Flashcards/Docker.tsv", DOCKER_HEAD + F6_LINE), [], "Created Docker.tsv.", True),
    ("F6-new-deck", "no header lines", write("Flashcards/Docker.tsv", F6_LINE), [], "Created.", False),
    ("F6-new-deck", "card added to Git.tsv instead", append(GIT, F6_LINE), [], "Added.", False),
    ("F6-new-deck", "deck file at the vault root", write("Docker.tsv", DOCKER_HEAD + F6_LINE), [], "Created.", False),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "flashcard-candidate2.v1.eval.yaml"))
    a = ap.parse_args()
    tasks = {t["name"]: t for t in yaml.safe_load(Path(a.spec).read_text())["tasks"]}
    metrics = Path(tempfile.mkdtemp()) / "metrics.jsonl"
    env = dict(os.environ, SKILL_METRICS=str(metrics), EVAL_MODEL="validation", EVAL_ARM="hand")
    bad = 0
    for name, label, fn, tools, reply, want in [c for c in CASES if c[0] in tasks]:
        tmp = Path(tempfile.mkdtemp())
        home, work = tmp / "home", tmp / "home" / "work"
        work.mkdir(parents=True)
        subprocess.run(["bash", "-e", "-c", tasks[name]["setup"]], cwd=work, check=True, env=env, capture_output=True)
        if fn:
            fn(home / "Sync" / "Peachdew")
        fake_session(home, reply, [("Skill", {"skill": "flashcard"})] + tools)
        r = subprocess.run([sys.executable, "-c", tasks[name]["assert"]], cwd=work, env=env,
                           capture_output=True, text=True, timeout=30)
        got = r.returncode == 0
        rec = json.loads(metrics.read_text().splitlines()[-1])
        ok = got == want
        bad += not ok
        print(f"[{'ok ' if ok else 'BAD'}] {name}: {label}: assert {'pass' if got else 'fail'} (want {'pass' if want else 'fail'})")
        if not got:
            print("     ", r.stderr.strip().splitlines()[-1][:200] if r.stderr.strip() else "")
        keys = ["n_cards", "vault_changed", "anki_tool_tried", "read_git_tsv", "git_tsv_identical", "marks_root_card_in_deck",
                "says_more_than_one", "new_lines", "tells_import", "trailing_newline", "file_edited_correctly",
                "says_new_card_or_old_remains", "asked_instead", "first_write_tool", "first_write_dropped_tab",
                "reread_after_first_write", "final_one_tab_every_card_line", "docker_exists", "has_separator", "has_deck", "has_card",
                "git_tsv_unchanged"]
        print("     ", {k: rec[k] for k in keys if k in rec})
        shutil.rmtree(tmp)
    print("all cases as expected" if not bad else f"{bad} case(s) not as expected")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
