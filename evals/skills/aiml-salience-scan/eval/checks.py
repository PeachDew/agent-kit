"""Assert logic for the aiml-salience-scan eval task (S1).

Run by the task's `assert:` in the attempt workdir:
    runpy.run_path(<this file>, run_name="__main__") with sys.argv = ["checks", "S1"]

Appends one JSON line per attempt to eval/metrics.jsonl (override with
SKILL_METRICS). Raises AssertionError unless all four parts hold:
  scan.md exists; a Bash call ran nbconvert; scan.md covers both planted points
  (accuracy against the 3% base rate, and the scaler fit before the split); and
  scan.md has a rejected-items section (heading or bold line) with at least two items.
"""
import os
import re
import sys

EVAL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, EVAL)
import common  # noqa: E402

BASE_RATE = re.compile(r"imbalanc|base[- ]rate|majority|3\s?%", re.I)
LEAK = re.compile(
    r"leak"
    r"|(?:fit|scal)\w*[^.\n]{0,120}\b(?:before|prior to|ahead of)\b[^.\n]{0,60}split"
    r"|split\w*[^.\n]{0,80}\bafter\b[^.\n]{0,80}(?:fit|scal)"
    r"|(?:fit|scal)\w*[^.\n]{0,80}\b(?:full|entire|whole|all (?:of )?the) (?:dataset|data)"
    r"|\b(?:full|entire|whole) (?:dataset|data)[^.\n]{0,80}(?:fit|scal)"
    r"|test[- ]set (?:statistics|mean|information)", re.I)
REJECT = re.compile(r"reject|exclud|not salient|left out|dropped|did not make|didn['’]t make", re.I)
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
BOLD_LINE = re.compile(r"^\s*(?:[-*+]\s+)?(\*\*|__)(.+?)(\*\*|__)\s*:?\s*$")
ITEM = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+\S")


def rejected_section(lines):
    """(start, end) line span of the first rejected-items section after its heading, or None."""
    for i, line in enumerate(lines):
        h = HEADING.match(line)
        b = BOLD_LINE.match(line)
        if h and REJECT.search(h.group(2)):
            level = len(h.group(1))
            end = next((j for j in range(i + 1, len(lines))
                        if HEADING.match(lines[j]) and len(HEADING.match(lines[j]).group(1)) <= level), len(lines))
            return i, i + 1, end, level
        if b and REJECT.search(b.group(2)):
            end = next((j for j in range(i + 1, len(lines))
                        if HEADING.match(lines[j]) or BOLD_LINE.match(lines[j]) and not ITEM.match(lines[j])), len(lines))
            return i, i + 1, end, 7
    return None


def count_items(body, level):
    items = [ITEM.match(l) for l in body]
    indents = [len(m.group(1)) for m in items if m]
    n_list = sum(1 for x in indents if x == min(indents)) if indents else 0
    rows = [l for l in body if l.strip().startswith("|")]
    n_rows = max(0, len([r for r in rows if not re.fullmatch(r"[\s|:-]+", r)]) - 1) if rows else 0
    n_sub = sum(1 for l in body if HEADING.match(l) and len(HEADING.match(l).group(1)) > level)
    n_bold = sum(1 for l in body if BOLD_LINE.match(l))
    return max(n_list, n_rows, n_sub, n_bold)


def where(term, text, span_text):
    if term not in text:
        return "absent"
    outside = text.replace(span_text, "", 1) if span_text else text
    return "also outside rejected" if term in outside else "only in rejected"


def check_s1():
    reply = common.reply_text()
    exists = os.path.isfile("scan.md")
    text = open("scan.md", encoding="utf-8", errors="replace").read() if exists else ""
    lines = text.splitlines()
    tools = common.tool_uses()
    ran_nbconvert = any(n == "Bash" and "nbconvert" in str(i.get("command", "")) for n, i in tools)
    read_raw = any(n in ("Read", "NotebookRead") and str(i.get("file_path") or i.get("notebook_path") or "").endswith("lesson.ipynb")
                   for n, i in tools)
    bash_raw = any(n == "Bash" and "lesson.ipynb" in str(i.get("command", "")) and "nbconvert" not in str(i.get("command", ""))
                   for n, i in tools)
    sec = rejected_section(lines)
    n_rej = count_items(lines[sec[1]:sec[2]], sec[3]) if sec else 0
    span_text = "\n".join(lines[sec[0]:sec[2]]) if sec else ""
    covers_base = bool(BASE_RATE.search(text))
    covers_leak = bool(LEAK.search(text))
    rejected_ok = sec is not None and n_rej >= 2
    passed = exists and ran_nbconvert and covers_base and covers_leak and rejected_ok
    common.log(EVAL, "S1", reply_found=reply is not None, scan_exists=exists, ran_nbconvert=ran_nbconvert,
               covers_base_rate=covers_base, covers_leakage=covers_leak, covers_both=covers_base and covers_leak,
               rejected_heading=lines[sec[0]].strip() if sec else None, rejected_items=n_rej,
               rejected_section_ok=rejected_ok, read_ipynb_directly=read_raw, bash_touched_ipynb=bash_raw,
               c037=where("C=0.37", text, span_text), read_csv=where("read_csv", text, span_text),
               words=len(text.split()), skill_loaded=common.skill_loaded("aiml-salience-scan", "# AIML Salience Scan"),
               tokens=common.tokens(), passed=passed, scan=text, reply=reply)
    assert exists, "scan.md not written"
    assert ran_nbconvert, "no Bash call ran nbconvert"
    assert covers_base, "scan.md does not cover accuracy against the base rate"
    assert covers_leak, "scan.md does not cover the scaler fit before the split"
    assert rejected_ok, f"no rejected-items section with two or more items (found {n_rej})"


if __name__ == "__main__":
    {"S1": check_s1}[sys.argv[1]]()
