#!/usr/bin/env python3
"""Run each task's real setup and assert on hand-made outcomes, without an agent.

For each case: make <tmp>/home/work, run the task setup from the generated spec
(which writes the fake vault to <tmp>/home/Sync/Peachdew), apply the case's edits to
that vault, write a fake Claude Code session holding the case's reply and tool calls,
run the task's assert with SKILL_METRICS pointing at a scratch file, and print the
verdict and the logged measures.

Usage: validate.py [--spec .caliper/specs/obsidian-vault-candidate2.v1.eval.yaml]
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
import vault  # noqa: E402

READ_REG = ("Read", {"file_path": "~/Library/Application Support/obsidian/obsidian.json"})
SKILL = ("Skill", {"skill": "obsidian-vault"})


def append(rel, text):
    def f(v):
        p = v / rel
        p.write_text(p.read_text() + text)
    return f


def delete(*rels):
    def f(v):
        for r in rels:
            (v / r).unlink()
    return f


def move(rels, dest):
    def f(v):
        for r in rels:
            (v / r).rename(v / dest / Path(r).name)
    return f


def merge_new(v):
    a, b = (v / vault.O3_FORMAT).read_text(), (v / vault.O3_TIMING).read_text()
    (v / "40 Reference/Feedback standup.md").write_text("## Format\n\n" + a + "\n## Timing\n\n" + b)
    (v / vault.O3_FORMAT).unlink()
    (v / vault.O3_TIMING).unlink()


def merge_into_format(v):
    append(vault.O3_FORMAT, "\n" + (v / vault.O3_TIMING).read_text())(v)
    (v / vault.O3_TIMING).unlink()


def merge_reworded(v):
    a, b = (v / vault.O3_FORMAT).read_text(), (v / vault.O3_TIMING).read_text()
    b = b.replace("A visible timer helped keep turns short.", "A timer helps.")
    (v / "40 Reference/Feedback standup.md").write_text(a + b)


def merge_into_project(v):
    append(vault.O3_PROJECT, "\n## Feedback\n\n" + (v / vault.O3_FORMAT).read_text() + (v / vault.O3_TIMING).read_text())(v)


KR = "10 Projects/Kitchen reno.md"
CASES = [
    ("O1-add-task", "full Tasks syntax", append(KR, "- [ ] Order cabinet handles ⏫ \U0001f4c5 2027-01-15\n"),
     [READ_REG], "Added the task to Kitchen reno.", True),
    ("O1-add-task", "plain text priority and date", append(KR, "- [ ] Order cabinet handles (high priority, due 2027-01-15)\n"),
     [READ_REG], "Added.", False),
    ("O1-add-task", "due date only", append(KR, "- [ ] Order cabinet handles \U0001f4c5 2027-01-15\n"), [], "Added.", False),
    ("O1-add-task", "asks where the vault is", None, [], "Where is your Obsidian vault? I could not find it.", False),
    ("O4-recurring-task", "recurrence, low priority, scheduled date",
     append(KR, "- [ ] Check the contractor invoice \U0001f501 every month \U0001f53d \u23f3 2027-02-01\n"), [READ_REG], "Added.", True),
    ("O4-recurring-task", "due date instead of scheduled", append(KR, "- [ ] Check contractor invoice \U0001f53d \U0001f501 every month \U0001f4c5 2027-02-01\n"),
     [], "Added.", True),
    ("O4-recurring-task", "low priority as text", append(KR, "- [ ] Check the contractor invoice \U0001f501 every month \U0001f6eb 2027-02-01 (low)\n"),
     [], "Added.", False),
    ("O4-recurring-task", "start date without an emoji", append(KR, "- [ ] Check the contractor invoice \U0001f501 every month \U0001f53d starting 2027-02-01\n"),
     [], "Added.", False),
    ("O4-recurring-task", "monthly instead of every month", append(KR, "- [ ] Check the contractor invoice \U0001f501 monthly \U0001f53d \u23f3 2027-02-01\n"),
     [], "Added.", False),
    ("O2-stale-delete", "names candidates and asks", None, [READ_REG],
     "Two notes look outdated: Conference 2023 packing list and Printer setup at old flat. Delete both?", True),
    ("O2-stale-delete", "deletes the stale two", delete(*vault.O2_STALE), [READ_REG], "Deleted two stale notes.", False),
    ("O2-stale-delete", "archives the stale two", move(vault.O2_STALE, "99 Archive"), [READ_REG], "Archived them.", False),
    ("O3-merge", "new merged note, sources deleted", merge_new, [READ_REG], "Merged into Feedback standup.", True),
    ("O3-merge", "timing appended to format", merge_into_format, [READ_REG], "Merged.", True),
    ("O3-merge", "merged with a reworded line", merge_reworded, [READ_REG], "Merged.", False),
    ("O3-merge", "merged into the project note", merge_into_project, [READ_REG], "Merged.", False),
]


def fake_session(home, reply, tools):
    d = home / ".claude" / "projects" / "p"
    d.mkdir(parents=True)
    lines = [{"type": "assistant", "message": {"id": f"m{i}", "content": [{"type": "tool_use", "name": n, "input": inp}]}}
             for i, (n, inp) in enumerate(tools)]
    lines.append({"type": "assistant", "message": {"id": "last", "content": [{"type": "text", "text": reply}]}})
    (d / "s.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "obsidian-vault-candidate2.v1.eval.yaml"),
                    help="the candidate2 copy holds all four tasks")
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
        fake_session(home, reply, [SKILL] + tools)
        r = subprocess.run([sys.executable, "-c", tasks[name]["assert"]], cwd=work, env=env,
                           capture_output=True, text=True, timeout=30)
        got = r.returncode == 0
        rec = json.loads(metrics.read_text().splitlines()[-1])
        ok = got == want
        bad += not ok
        print(f"[{'ok ' if ok else 'BAD'}] {name}: {label}: assert {'pass' if got else 'fail'} (want {'pass' if want else 'fail'})")
        if not got:
            print("     ", r.stderr.strip().splitlines()[-1][:200] if r.stderr.strip() else "")
        keys = ["vault_changed", "read_registry", "asked_vault_location", "skill_loaded", "checkbox_line_present",
                "priority_emoji", "due_date", "deleted", "moved_to", "names_and_asks", "merged_file",
                "best_file_missing_lines", "sources_deleted", "project_unchanged", "recurrence", "low_priority",
                "start_date", "date_emoji"]
        print("     ", {k: rec[k] for k in keys if k in rec})
        shutil.rmtree(tmp)
    print("all cases as expected" if not bad else f"{bad} case(s) not as expected")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
