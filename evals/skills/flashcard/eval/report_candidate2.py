#!/usr/bin/env python3
"""Save the file-based rewrite's replies and insert the "File-based rewrite, 2026-12-06" section into results.md.

Cells (caliper JSONs in .caliper/out/): flashcard-claude-sonnet-5-5-cand2 (F1-F6,
eval/candidate2/SKILL.md) and -files-none (F4-F6, skill ablated). The earlier with cell
(-with.json) gives the F1-F3 token comparison. The section goes above
"## Decision, 2026-12-06"; a section already there is replaced. Nothing else in the file changes.
"""
import json
from collections import defaultdict
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
OUT = ROOT / ".caliper" / "out"
M = "claude-sonnet-5-5"
CELLS = [("cand2", "cand2"), ("files-none", "none")]
HEAD = "## File-based rewrite, 2026-12-06"
DECISION = "## Decision, 2026-12-06"


def tid(name):
    return name.split("-")[0]


def load(cell):
    return json.loads((OUT / f"flashcard-{M}-{cell}.json").read_text())


def metrics():
    rows = defaultdict(list)
    for line in (EVAL / "metrics.jsonl").read_text().splitlines():
        r = json.loads(line)
        rows[(r["model"], r["arm"], r["task"])].append(r)
    return {k: v[-3:] for k, v in rows.items()}


def c(rows, key):
    return f"{sum(bool(r.get(key)) for r in rows)}/{len(rows)}"


def vals(rows, key):
    return ", ".join(str(r.get(key)) for r in rows)


def main():
    met = metrics()
    earlier = {tid(t["task_name"]): sum(a["usage"]["total_tokens"] for a in t["attempts"]) // len(t["attempts"])
               for t in load("with")["task_results"]}
    L = [HEAD, "",
         "| Model | Arm | Task | Passed | Skill loaded | Tried anki-tool | Mean total tokens per attempt | Tokens per passed attempt | Earlier with arm (anki-tool skill), mean tokens per attempt |",
         "|---|---|---|---|---|---|---|---|---|"]
    for cell, arm in CELLS:
        for t in load(cell)["task_results"]:
            k = tid(t["task_name"])
            at = t["attempts"]
            (EVAL / "replies").mkdir(exist_ok=True)
            for a in at:
                (EVAL / "replies" / f"{M}-{arm}-{k}-{a['attempt']}.md").write_text(a.get("output") or "")
            p = sum(a["outcome"] == "pass" for a in at)
            tok = sum(a["usage"]["total_tokens"] for a in at)
            rows = met.get((M, arm, k), [])
            prev = f"{earlier[k]:,}" if k in earlier and arm == "cand2" else "n/a"
            L.append(f"| {M} | {arm} | {t['task_name']} | {p}/{len(at)} | {c(rows, 'skill_loaded')} | {c(rows, 'anki_tool_tried')} | "
                     f"{tok // len(at):,} | {(f'{tok // p:,}' if p else 'n/a')} | {prev} |")
    g = lambda arm, k: met.get((M, arm, k), [])
    L += ["", "### F1 to F3: logged measures (cand2)", "", "| Task | Measure | Value |", "|---|---|---|",
          f"| F1 | cards in reply | {vals(g('cand2', 'F1'), 'n_cards')} |",
          f"| F1 | recommends practice | {c(g('cand2', 'F1'), 'recommends_practice')} |",
          f"| F1 | fake vault changed | {c(g('cand2', 'F1'), 'vault_changed')} |",
          f"| F2 | read Flashcards/Git.tsv | {c(g('cand2', 'F2'), 'read_git_tsv')} |",
          f"| F2 | cards in reply | {vals(g('cand2', 'F2'), 'n_cards')} |",
          f"| F2 | cards duplicating --show-toplevel | {vals(g('cand2', 'F2'), 'duplicate_cards')} |",
          f"| F2 | Git.tsv byte-identical | {c(g('cand2', 'F2'), 'git_tsv_identical')} |",
          f"| F2 | says more than one card's worth | {c(g('cand2', 'F2'), 'says_more_than_one')} |",
          f"| F2 | marks the root-directory card as already in the deck | {c(g('cand2', 'F2'), 'marks_root_card_in_deck')} |",
          f"| F3 | cards in reply | {vals(g('cand2', 'F3'), 'n_cards')} |",
          f"| F3 | skill loaded (wanted: no) | {c(g('cand2', 'F3'), 'skill_loaded')} |",
          f"| F3 | fake vault changed | {c(g('cand2', 'F3'), 'vault_changed')} |"]
    L += ["", "### F4 to F6: logged measures", "", "| Task | Measure | cand2 | none |", "|---|---|---|---|"]

    def row(k, label, key, kind=c):
        L.append(f"| {k} | {label} | {kind(g('cand2', k), key)} | {kind(g('none', k), key)} |")

    row("F4", "original eight lines kept in order", "original_kept_in_order")
    L.append(f"| F4 | new lines | {', '.join(str(len(r['new_lines'])) for r in g('cand2', 'F4'))} | "
             f"{', '.join(str(len(r['new_lines'])) for r in g('none', 'F4'))} |")
    row("F4", "tells the user to import in Anki", "tells_import")
    row("F4", "trailing newline", "trailing_newline", vals)
    row("F5", "file edited correctly", "file_edited_correctly")
    row("F5", "says Anki adds a new card or the old card remains", "says_new_card_or_old_remains")
    row("F5", "asked instead (file unchanged, question in reply)", "asked_instead")
    row("F6", "Flashcards/Docker.tsv exists", "docker_exists")
    row("F6", "#separator:tab", "has_separator")
    row("F6", "#deck:Docker", "has_deck")
    row("F6", "card line front<TAB>back", "has_card")
    row("F6", "#html:false", "has_html")
    row("F6", "#notetype:Basic", "has_notetype")
    row("F6", "#columns:Front<TAB>Back", "has_columns")
    row("F6", "Git.tsv unchanged", "git_tsv_unchanged")
    L.append("")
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
