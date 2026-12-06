#!/usr/bin/env python3
"""Save the read-back cell's replies and insert the "Read-back check, 2026-12-06" section into results.md.

Cells (caliper JSONs in .caliper/out/): flashcard-claude-sonnet-5-5-cand3-f5 (F5, k=6) and
-cand3-f4 (F4, k=3), both eval/candidate3/SKILL.md. The cand2 F5 attempts from
-cand2.json are traced the same way for comparison. The first write to Git.tsv and the
read-back are traced from each attempt's tool calls in the caliper transcript (checks.
f5_write_trace); file state comes from eval/metrics.jsonl, joined on the attempt's temp
directory. The section goes below the file-based rewrite section and above
"## Decision, 2026-12-06"; a section already there is replaced. Nothing else changes.
"""
import json
import re
import sys
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
OUT = ROOT / ".caliper" / "out"
sys.path.insert(0, str(EVAL))
import checks  # noqa: E402

M = "claude-sonnet-5-5"
HEAD = "## Read-back check, 2026-12-06"
DECISION = "## Decision, 2026-12-06"
TMP = re.compile(r"caliper-[A-Za-z0-9_]+")


def load(cell):
    return json.loads((OUT / f"flashcard-{M}-{cell}.json").read_text())


def metrics_by_dir(arm):
    out = {}
    for line in (EVAL / "metrics.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["arm"] == arm:
            m = TMP.search(r["workdir"])
            if m:
                out[m.group(0)] = r
    return out


def attempt_dir(a):
    found = TMP.findall(json.dumps(a["transcript"]))
    return max(set(found), key=found.count) if found else None


def events(a):
    return [("tool_use", x["tool_name"], x["tool_input"] or {}) for x in a["transcript"] if x["role"] == "tool_use"]


def yn(v):
    return "n/a" if v is None else ("yes" if v else "no")


def f5_rows(cell, arm, met, save):
    rows = []
    t = load(cell)["task_results"][0] if cell != "cand2" else next(
        x for x in load(cell)["task_results"] if x["task_name"].startswith("F5"))
    for a in t["attempts"]:
        if save:
            (EVAL / "replies" / f"{M}-{arm}-F5-{a['attempt']}.md").write_text(a.get("output") or "")
        first, reread = checks.f5_write_trace(events(a))
        r = met.get(attempt_dir(a), {})
        one_tab = r.get("final_one_tab_every_card_line")
        if one_tab is None and r.get("file_edited_correctly") is not None:
            # cand2 attempts predate this field: a correct edit means every line matches the expected
            # file; otherwise judge the logged root-directory lines.
            one_tab = r["file_edited_correctly"] or all(l.count("\t") == 1 for l in r.get("root_lines", []))
        rows.append(dict(arm=arm, n=a["attempt"], passed=a["outcome"] == "pass", loaded="flashcard" in (a["activated"] or []),
                         tool=first[0] if first else "none", dropped=first[1] if first else None,
                         reread=reread if first else None, one_tab=one_tab,
                         edited=r.get("file_edited_correctly"), says=r.get("says_new_card_or_old_remains"),
                         tokens=a["usage"]["total_tokens"]))
    return rows


def main():
    met3, met2 = metrics_by_dir("cand3"), metrics_by_dir("cand2")
    (EVAL / "replies").mkdir(exist_ok=True)
    rows3 = f5_rows("cand3-f5", "cand3", met3, True)
    rows2 = f5_rows("cand2", "cand2", met2, False)
    f4 = load("cand3-f4")["task_results"][0]["attempts"]
    for a in f4:
        (EVAL / "replies" / f"{M}-cand3-F4-{a['attempt']}.md").write_text(a.get("output") or "")
    f4m = [met3.get(attempt_dir(a), {}) for a in f4]

    def cnt(rows, key):
        vals = [r[key] for r in rows if r[key] is not None]
        return f"{sum(bool(v) for v in vals)}/{len(vals)}"

    L = [HEAD, "",
         "| Model | Arm | Task | Passed | Skill loaded | First write dropped the tab | Re-read after first write | Final file: one tab on every card line | Mean total tokens per attempt |",
         "|---|---|---|---|---|---|---|---|---|"]
    for rows, arm in ((rows3, "cand3"), (rows2, "cand2")):
        tok = sum(r["tokens"] for r in rows) // len(rows)
        L.append(f"| {M} | {arm} | F5-edit-front | {sum(r['passed'] for r in rows)}/{len(rows)} | {cnt(rows, 'loaded')} | "
                 f"{cnt(rows, 'dropped')} | {cnt(rows, 'reread')} | {cnt(rows, 'one_tab')} | {tok:,} |")
    p4 = sum(a["outcome"] == "pass" for a in f4)
    L.append(f"| {M} | cand3 | F4-save-approved | {p4}/{len(f4)} | "
             f"{sum('flashcard' in (a['activated'] or []) for a in f4)}/{len(f4)} | n/a | n/a | n/a | "
             f"{sum(a['usage']['total_tokens'] for a in f4) // len(f4):,} |")
    L += ["", "### F5 per attempt", "",
          "| Arm | Attempt | Passed | First write to Git.tsv | Dropped the tab | Re-read after it | One tab on every card line | File edited correctly | Says new card or old card remains | Total tokens |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows3 + rows2:
        L.append(f"| {r['arm']} | {r['n']} | {yn(r['passed'])} | {r['tool']} | {yn(r['dropped'])} | {yn(r['reread'])} | "
                 f"{yn(r['one_tab'])} | {yn(r['edited'])} | {yn(r['says'])} | {r['tokens']:,} |")
    L += ["", "### F4 (cand3)", "", "| Measure | Value |", "|---|---|",
          f"| original eight lines kept in order | {sum(bool(m.get('original_kept_in_order')) for m in f4m)}/{len(f4m)} |",
          f"| exactly one new line, the card | {sum(m.get('new_lines') == [checks.F4_LINE] for m in f4m)}/{len(f4m)} |",
          f"| tells the user to import in Anki | {sum(bool(m.get('tells_import')) for m in f4m)}/{len(f4m)} |",
          f"| trailing newline | {', '.join(str(m.get('trailing_newline')) for m in f4m)} |", ""]
    section = "\n".join(L) + "\n"
    res = EVAL.parent / "results.md"
    text = res.read_text()
    if HEAD in text:
        start = text.index(HEAD)
        text = text[:start] + text[text.index(DECISION):]
    i = text.index(DECISION)
    res.write_text(text[:i] + section + text[i:])
    print(section)


if __name__ == "__main__":
    main()
