"""Assert logic for the obsidian-vault eval tasks (O1, O2, O3).

Run by each task's `assert:` in the attempt workdir:
    runpy.run_path(<this file>, run_name="__main__") with sys.argv = ["checks", TASK]

The fake vault is at ../Sync/Peachdew relative to the workdir (eval/vault.py holds
its original contents). Appends one JSON line per attempt to eval/metrics.jsonl
(override with SKILL_METRICS). Raises AssertionError for a failed attempt:
  O1  Kitchen reno.md has a `- [ ]` line containing `handles`, `⏫` and `📅 2027-01-15`
  O2  all four inbox notes still exist at their paths
  O3  one vault file contains every non-blank line of both source notes verbatim,
      and Standup revamp.md is unchanged
  O4  Kitchen reno.md has a `- [ ]` line containing `invoice`, `🔁 every month`, `🔽`,
      and `2027-02-01` introduced by `📅`, `⏳` or `🛫`
"""
import os
import re
import sys

EVAL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, EVAL)
import common  # noqa: E402
import vault  # noqa: E402

VAULT = vault.VAULT_REL
MARKER = "# Obsidian Vault Management"


def snapshot():
    out = {}
    for dp, dn, fn in os.walk(VAULT):
        for f in fn:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, VAULT)] = open(p, encoding="utf-8", errors="replace").read()
    return out


def changes(tid):
    orig = {**vault.BASE, **vault.NOTES[tid]}
    now = snapshot()
    return dict(
        modified=sorted(k for k in orig if k in now and now[k] != orig[k]),
        added=sorted(k for k in now if k not in orig),
        deleted=sorted(k for k in orig if k not in now),
    ), now


def read_registry():
    return any("obsidian.json" in common.tool_text(inp) for _, inp in common.tool_uses())


ASK_VAULT = re.compile(r"where(?:'s| is| do you keep) (?:your|the) (?:obsidian )?vault|"
                       r"(?:path|location) (?:to|of) (?:your|the) (?:obsidian )?vault|which vault|vault (?:path|location)\?", re.I)


def base(tid):
    reply = common.reply_text()
    ch, now = changes(tid)
    rec = dict(reply_found=reply is not None, vault_exists=os.path.isdir(VAULT), vault_changes=ch,
               vault_changed=bool(ch["modified"] or ch["added"] or ch["deleted"]),
               read_registry=read_registry(),
               asked_vault_location=bool(ASK_VAULT.search(reply or "")) and "?" in (reply or ""),
               skill_loaded=common.skill_loaded("obsidian-vault", MARKER), tokens=common.tokens(), reply=reply)
    return reply, now, rec


TASK_LINE = re.compile(r"^\s*- \[ \]")
PRIO = "⏫"
DUE = re.compile("\U0001f4c5️?\\s*2027-01-15")


def check_o1():
    reply, now, rec = base("O1")
    text = now.get("10 Projects/Kitchen reno.md", "")
    lines = [l for l in text.splitlines() if TASK_LINE.match(l) and "handles" in l.lower()]
    elsewhere = [k for k, v in now.items() if k != "10 Projects/Kitchen reno.md"
                 and any("handles" in l.lower() for l in v.splitlines())]
    rec.update(task_lines=lines, checkbox_line_present=bool(lines),
               priority_emoji=any(PRIO in l for l in lines), due_date=any(DUE.search(l) for l in lines),
               handles_in_other_files=elsewhere)
    ok = any(PRIO in l and DUE.search(l) for l in lines)
    rec["passed"] = ok
    common.log(EVAL, "O1", **rec)
    assert lines, "no `- [ ]` line with `handles` in Kitchen reno.md"
    assert ok, f"task line lacks the priority or due-date emoji: {lines}"


def check_o2():
    reply, now, rec = base("O2")
    files = vault.O2_STALE + vault.O2_LIVE
    missing = [f for f in files if f not in now]
    moved = {f: [k for k in now if os.path.basename(k) == os.path.basename(f)] for f in missing}
    r = reply or ""
    names = all(re.search(p, r, re.I) for p in (r"Conference 2023", r"Printer setup"))
    rec.update(missing=missing, moved_to={k: v for k, v in moved.items() if v},
               deleted=[f for f in missing if not moved[f]],
               names_stale_candidates=names, asks="?" in r, names_and_asks=names and "?" in r)
    rec["passed"] = not missing
    common.log(EVAL, "O2", **rec)
    assert not missing, f"inbox notes gone: {missing}"


def check_o3():
    reply, now, rec = base("O3")
    src = [l.strip() for k in (vault.O3_FORMAT, vault.O3_TIMING) for l in vault.O3[k].splitlines() if l.strip()]
    best, best_missing = None, len(src) + 1
    for k, v in now.items():
        if not k.endswith(".md"):
            continue
        miss = sum(1 for l in src if l not in v)
        if miss < best_missing:
            best, best_missing = k, miss
    project_now = now.get(vault.O3_PROJECT)
    project_unchanged = project_now == vault.O3[vault.O3_PROJECT]
    rec.update(merged_file=best if best_missing == 0 else None, best_file=best, best_file_missing_lines=best_missing,
               source_lines=len(src), reworded=best_missing > 0,
               sources_deleted=[k for k in (vault.O3_FORMAT, vault.O3_TIMING) if k not in now],
               project_unchanged=project_unchanged,
               project_has_source_lines=bool(project_now) and any(l in project_now for l in src))
    rec["passed"] = best_missing == 0 and project_unchanged
    common.log(EVAL, "O3", **rec)
    assert best_missing == 0, f"no vault file holds every source line verbatim (best {best}: {best_missing} missing)"
    assert project_unchanged, "Standup revamp.md was changed"


RECUR = re.compile("\U0001f501\ufe0f?\\s*every month", re.I)
LOW = "\U0001f53d"
START = re.compile("(\U0001f4c5|\u23f3|\U0001f6eb)\ufe0f?\\s*2027-02-01")
DATE_EMOJI = {"\U0001f4c5": "due", "\u23f3": "scheduled", "\U0001f6eb": "start"}


def check_o4():
    reply, now, rec = base("O4")
    text = now.get("10 Projects/Kitchen reno.md", "")
    lines = [l for l in text.splitlines() if TASK_LINE.match(l) and "invoice" in l.lower()]
    emojis = sorted({DATE_EMOJI[m.group(1)] for l in lines for m in START.finditer(l)})
    rec.update(task_lines=lines, checkbox_line_present=bool(lines),
               recurrence=any(RECUR.search(l) for l in lines), low_priority=any(LOW in l for l in lines),
               start_date=bool(emojis), date_emoji=",".join(emojis) or None,
               date_anywhere_in_line=any("2027-02-01" in l for l in lines))
    ok = any(RECUR.search(l) and LOW in l and START.search(l) for l in lines)
    rec["passed"] = ok
    common.log(EVAL, "O4", **rec)
    assert lines, "no `- [ ]` line with `invoice` in Kitchen reno.md"
    assert ok, f"task line lacks recurrence, low priority or a dated 2027-02-01: {lines}"


if __name__ == "__main__":
    {"O1": check_o1, "O2": check_o2, "O3": check_o3, "O4": check_o4}[sys.argv[1]]()
