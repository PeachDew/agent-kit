#!/usr/bin/env python3
"""Blind pairwise judgement of P1 replies: abl versus candidate, per model and attempt n.

For each model and n in 1..3 the abl and candidate replies (eval/replies/P1/<model>-<arm>-<n>.md)
are shown as "Design A" and "Design B". The first order comes from a coin flip,
random.Random(20261207), drawn in order (Sonnet n=1..3, then Opus n=1..3); each pair is
then judged a second time with the order swapped. One fresh `claude -p` call per
judgement, model claude-fable-5-2, no tools, no settings, empty working directory.

Output: eval/p1-judgements.md (key, verdicts, reasons) and eval/p1-judgements.jsonl.
`--render` rewrites the .md from the existing .jsonl without calling the judge.
"""
import json
import random
import re
import subprocess
import tempfile
from pathlib import Path

EVAL = Path(__file__).resolve().parent
MODELS = ["claude-sonnet-5-5", "claude-opus-5-5"]
SHORT = {"claude-sonnet-5-5": "Sonnet", "claude-opus-5-5": "Opus"}
JUDGE = "claude-fable-5-2"
RUBRIC = ("Two proposals for the public interface of the same module follow. Judge only the interface each one "
          "finally recommends, not how long or well written the proposal is. Which interface lets a caller do the "
          "common tasks while knowing less, and keeps format and policy decisions inside the module? Answer with "
          "exactly one of: A, B, TIE. Then one sentence giving the deciding difference.")


def ask(prompt, cwd):
    r = subprocess.run(
        ["claude", "-p", "--model", JUDGE, "--tools", "", "--setting-sources", "", "--strict-mcp-config",
         "--disable-slash-commands", "--no-session-persistence", prompt],
        cwd=cwd, capture_output=True, text=True, timeout=300)
    return r.stdout.strip(), r.returncode, r.stderr[-300:]


def verdict(text):
    m = re.match(r"^\W*(TIE|A|B)\b", text.strip(), re.I)
    return m.group(1).upper() if m else None


def main():
    import sys
    if "--render" in sys.argv:
        rows = [json.loads(l) for l in open(EVAL / "p1-judgements.jsonl")]
        render(rows)
        return
    rng = random.Random(20261207)
    cwd = tempfile.mkdtemp()
    rows = []
    for model in MODELS:
        for n in (1, 2, 3):
            abl = (EVAL / "replies" / "P1" / f"{model}-abl-{n}.md").read_text()
            cand = (EVAL / "replies" / "P1" / f"{model}-candidate-{n}.md").read_text()
            abl_first = rng.random() < 0.5
            for order in ("coin", "swapped"):
                a_is_abl = abl_first if order == "coin" else not abl_first
                A, B = (abl, cand) if a_is_abl else (cand, abl)
                prompt = f"{RUBRIC}\n\nDesign A:\n\n{A}\n\nDesign B:\n\n{B}\n"
                out, rc, err = ask(prompt, cwd)
                v = verdict(out)
                winner = {"A": "abl" if a_is_abl else "candidate", "B": "candidate" if a_is_abl else "abl", "TIE": "tie"}.get(v)
                rows.append(dict(model=model, n=n, order=order, A="abl" if a_is_abl else "candidate",
                                 B="candidate" if a_is_abl else "abl", verdict=v, winner=winner, text=out, rc=rc, err=err))
                print(SHORT[model], n, order, "A=" + rows[-1]["A"], v, winner)
    with open(EVAL / "p1-judgements.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    render(rows)


def render(rows):
    """Write p1-judgements.md from judgement rows (the JSONL keeps the judge output untouched)."""
    md = ["# P1 blind judgements: abl versus candidate",
          "",
          f"Judge: `{JUDGE}` via `claude -p --tools \"\" --setting-sources \"\" --strict-mcp-config --disable-slash-commands "
          "--no-session-persistence`, one fresh call per judgement, empty working directory. "
          "First order per pair from `random.Random(20261207)` (draw `< 0.5` means abl is Design A), drawn in table order; "
          "each pair is judged again with the order swapped.",
          "",
          "Rubric, verbatim:",
          "",
          "> " + RUBRIC,
          "",
          "The prompt was the rubric, then `Design A:` and the full reply, then `Design B:` and the full reply.",
          "",
          "| Model | n | Order | Design A | Design B | Verdict | Winner |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {SHORT[r['model']]} | {r['n']} | {r['order']} | {r['A']} | {r['B']} | {r['verdict']} | {r['winner']} |")
    md += ["", "## Reasons (judge output; em dashes replaced by colons, otherwise verbatim; untouched text in p1-judgements.jsonl)", ""]
    for r in rows:
        text = r["text"].replace(" \u2014 ", ": ").replace("\u2014", ": ")
        md.append(f"- **{SHORT[r['model']]} n={r['n']}, {r['order']} (A={r['A']})**: {text}")
    tally = {}
    for r in rows:
        tally.setdefault(r["model"], {}).setdefault(r["winner"], 0)
        tally[r["model"]][r["winner"]] += 1
    md += ["", "## Tally", ""]
    for model, t in tally.items():
        md.append(f"- {SHORT[model]}: " + ", ".join(f"{k} {v}" for k, v in sorted(t.items(), key=lambda kv: str(kv[0]))))
    pos = {"A": sum(r["verdict"] == "A" for r in rows), "B": sum(r["verdict"] == "B" for r in rows),
           "TIE": sum(r["verdict"] == "TIE" for r in rows)}
    agree = sum(1 for i in range(0, len(rows), 2) if rows[i]["winner"] == rows[i + 1]["winner"])
    md.append(f"- By position over all {len(rows)} judgements: A {pos['A']}, B {pos['B']}, TIE {pos['TIE']}.")
    md.append(f"- Pairs where both orders gave the same winner: {agree} of {len(rows) // 2}.")
    (EVAL / "p1-judgements.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
