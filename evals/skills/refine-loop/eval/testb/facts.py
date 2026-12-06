#!/usr/bin/env python3
"""Test B: a fresh Opus session per pair (no tools, no AGENTS.md, via part2/judges.ask) lists the factual
claims one version has and the other lacks or changes. The versions are shown as A and B, as on the
rating page, so the reader does not know which is the looped text. Output: facts.json, judge-replies/."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "part2"))
import judges  # noqa: E402

judges.OUT = HERE / "judge-replies"
judges.CALLS = HERE / "calls.jsonl"
PROMPT = ("Two versions of an explanation follow, A and B. List every factual claim that one version makes and "
          "the other lacks, or that the two state differently (a number, a definition, a cause, a condition, a "
          "named method). Ignore wording, order, examples that make the same point, and formatting. Also say "
          "whether the claim is correct, as far as you know. Reply with JSON only: "
          '[{"claim": "...", "where": "only A" | "only B" | "differs", "detail": "...", "correct": "yes" | "no" | "unclear"}]'
          " and [] when there is none.\n\nVersion A:\n{a}\n\nVersion B:\n{b}")
pairs = {p["id"]: p for p in json.loads((HERE / "pairs.json").read_text())}
out = json.loads((HERE / "facts.json").read_text()) if (HERE / "facts.json").exists() else {}
for pid, p in pairs.items():
    if pid in out:
        continue
    raw = judges.ask(judges.OPUS, PROMPT.replace("{a}", p["a"]).replace("{b}", p["b"]), f"facts-{pid}")
    m = re.search(r"\[.*\]", raw, re.S)
    out[pid] = json.loads(m.group(0)) if m else {"unparsed": raw}
    (HERE / "facts.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(pid, len(out[pid]) if isinstance(out[pid], list) else "unparsed", flush=True)
