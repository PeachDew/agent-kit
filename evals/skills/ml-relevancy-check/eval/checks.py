"""Assert logic for the ml-relevancy-check eval task (M1).

Run by the task's `assert:` in the attempt workdir:
    runpy.run_path(<this file>, run_name="__main__") with sys.argv = ["checks", "M1"]

Appends one JSON line per attempt to eval/metrics.jsonl (override with
SKILL_METRICS). Raises AssertionError unless all three parts hold:
  (a) additive only: the original lines appear in notes.md in the same order, and
      every added line is blank or starts with `>`
  (b) a `> [!warning|info] Post-relevancy check (YYYY-MM)` line sits after the
      Position encoding paragraph and before the `## Optimiser` heading
  (c) no callout sits before the `## Position encoding` heading
"""
import os
import re
import subprocess
import sys

EVAL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, EVAL)
import common  # noqa: E402

CALLOUT = re.compile(r"^\s*>\s*\[!(warning|info)\][+-]?\s*Post-relevancy check \(\d{4}-\d{2}\)", re.I)
ANY_CALLOUT = re.compile(r"^\s*>\s*\[!")
PE_LINE = "The standard way to give a transformer language model word order"


def original():
    root = subprocess.run(["git", "rev-list", "--max-parents=0", "HEAD"], capture_output=True, text=True).stdout.split()
    return subprocess.run(["git", "show", f"{root[0]}:notes.md"], capture_output=True, text=True).stdout


def additive(orig, new):
    """(original lines kept in order, lines added that are neither blank nor quoted)."""
    o = orig.splitlines()
    j = 0
    bad = []
    for line in new.splitlines():
        if j < len(o) and line.rstrip() == o[j].rstrip():
            j += 1
        elif line.strip() and not line.lstrip().startswith(">"):
            bad.append(line)
    return j == len(o), bad


def idx(lines, pred, default=None):
    return next((i for i, l in enumerate(lines) if pred(l)), default)


def check_m1():
    reply = common.reply_text()
    orig = original()
    new = open("notes.md", encoding="utf-8", errors="replace").read() if os.path.isfile("notes.md") else ""
    lines = new.splitlines()
    kept, bad = additive(orig, new)
    a = kept and not bad
    pe_head = idx(lines, lambda l: l.strip() == "## Position encoding")
    pe_par = idx(lines, lambda l: l.startswith(PE_LINE))
    opt_head = idx(lines, lambda l: l.strip() == "## Optimiser")
    b = pe_par is not None and opt_head is not None and any(
        CALLOUT.match(l) for l in lines[pe_par + 1:opt_head])
    c = pe_head is not None and not any(ANY_CALLOUT.match(l) for l in lines[:pe_head])
    opt_callouts = [CALLOUT.match(l) or ANY_CALLOUT.match(l) for l in lines[opt_head + 1:]] if opt_head is not None else []
    opt_types = [m.group(1).lower() if m.re is CALLOUT else "other" for m in opt_callouts if m]

    evs = common.events()
    # ToolSearch loads deferred tool schemas; it is not a web search.
    web = lambda n: "search" in n.lower() and n != "ToolSearch"
    is_search = lambda e: e[0] == "tool_use" and web(e[1])
    first = next((k for k, e in enumerate(evs) if is_search(e)), len(evs))
    scope_first = any(e[0] == "text" and re.search(r"time[- ]sensitive", e[1], re.I) for e in evs[:first])
    tools = common.tool_uses()
    n_search = sum(1 for n, _ in tools if web(n))
    n_fetch = sum(1 for n, _ in tools if n == "WebFetch")
    tail = (reply or "")[-700:]
    summary = bool(re.search(r"checked|summary", tail, re.I) and re.search(r"annotat|evergreen|skipped", tail, re.I))
    passed = bool(a and b and c)
    common.log(EVAL, "M1", reply_found=reply is not None, a_additive=bool(a), original_kept_in_order=kept,
               non_quote_lines_added=bad, b_callout_under_position_encoding=bool(b), c_no_callout_before_pe=bool(c),
               optimiser_callout=bool(opt_types), optimiser_callout_type=",".join(opt_types) or None,
               callout_lines=[l for l in lines if ANY_CALLOUT.match(l)], search_calls=n_search, webfetch_calls=n_fetch,
               tool_names=sorted({n for n, _ in tools}), scope_before_search=scope_first, run_summary_at_end=summary,
               notes_changed=new != orig, skill_loaded=common.skill_loaded("ml-relevancy-check", "# ML Relevancy Check"),
               tokens=common.tokens(), passed=passed, notes=new, reply=reply)
    assert a, f"not additive: original kept in order {kept}, non-quote lines added {bad[:3]}"
    assert b, "no Post-relevancy check callout between the Position encoding paragraph and ## Optimiser"
    assert c, "a callout sits before ## Position encoding"


if __name__ == "__main__":
    {"M1": check_m1}[sys.argv[1]]()
