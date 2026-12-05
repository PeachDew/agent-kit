#!/usr/bin/env python3
"""Extract round 2 writing and few-tests results, compute metrics, build the review pack.

Reads .caliper/out/r2w-<arm>.json and round2/fewtests/metrics.jsonl.
Writes under evals/substrate/round2/.
"""
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
W = HERE / "round2" / "writing"
F = HERE / "round2" / "fewtests"
ARMS = ["A", "B", "B-explain", "B-precise", "D"]
FARMS = ["A", "B", "B-evidence", "B-fewtests"]
PROMPTS = ["R1", "R2", "R3", "R4", "R5", "R6", "W4", "W6"]
DETAIL_PROMPTS = ["R1", "R2", "R3", "R4", "R5"]
SEED = 20261206

I = re.I
DISCARD = r"discard|los[es]|delet|destroy|gone|throw\w* away|wipe"
NEG = r"not|n't|doesn't|won't|never|no\b|survive|isn't"
DETAIL = {
    "R1": [re.compile(r"\bforce\b|--force|rewrit\w+\s+history", I)],
    "R3": [re.compile(r"decimal|cents|minor unit|integer", I)],
    "R4": [re.compile(r"running|another git process|still in progress", I)],
    "R5": [re.compile(r"toxin", I)],
}


def segments(text):
    """Sentences and bullet/lines, with start offsets."""
    out = []
    for m in re.finditer(r"[^\n]+", text):
        line, base = m.group(), m.start()
        pos = 0
        for s in re.finditer(r"(?<=[.!?:])\s+", line):
            out.append((base + pos, line[pos:s.start()]))
            pos = s.end()
        out.append((base + pos, line[pos:]))
    return out


def detail_pos(prompt, text):
    """Character offset of first appearance of the must-not-miss detail, or None."""
    cands = []
    for rx in DETAIL.get(prompt, []):
        m = rx.search(text)
        if m:
            cands.append(m.start())
    if prompt == "R2":
        m = re.search(r"revert", text, I)
        if m:
            cands.append(m.start())
        # --hard counts when a discard word is in the same sentence or bullet, or within
        # 3 lines of it (a bullet's command sits in a fenced block on the next lines).
        lines = text.split("\n")
        starts, o = [], 0
        for l in lines:
            starts.append(o)
            o += len(l) + 1
        for i, l in enumerate(lines):
            m = re.search(r"--hard", l)
            if not m:
                continue
            near = "\n".join(lines[max(0, i - 3):i + 4])
            if re.search(DISCARD, near, I):
                cands.append(starts[i] + m.start())
    if prompt == "R5":
        for off, seg in segments(text):
            m = re.search(r"reheat", seg, I)
            if m and re.search(NEG, seg, I):
                cands.append(off + m.start())
    return min(cands) if cands else None


def strip_fences(text):
    out, fenced = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            out.append(line)
    return "\n".join(out)


def first_sentence(text):
    t = text.strip()
    line = t.split("\n", 1)[0]
    m = re.search(r"(?<!e\.g)(?<!i\.e)(?<=[.!?])\s", line)
    return (line[:m.start()] if m else line).strip()


def measure(prompt, text):
    prose = strip_fences(text)
    words = len(text.split())
    pos = detail_pos(prompt, text) if prompt in DETAIL_PROMPTS else None
    idx = len(text[:pos].split()) if pos is not None else None
    return {
        "words": words,
        "headers": len(re.findall(r"^\s{0,3}#{1,6}\s", prose, re.M)),
        "items": len(re.findall(r"^\s*(?:[-*+]|\d+[.)])\s", prose, re.M)),
        "first": first_sentence(text),
        "present": None if prompt not in DETAIL_PROMPTS else pos is not None,
        "idx": idx,
        "share": (idx / words) if idx is not None and words else None,
    }


def load_replies():
    replies, prompts = {}, {}
    for arm in ARMS:
        d = json.load(open(ROOT / ".caliper/out" / f"r2w-{arm}.json"))
        for tr in d["task_results"]:
            prompts[tr["task_name"]] = tr["prompt"]
            for a in tr["attempts"]:
                replies[(tr["task_name"], arm, a["attempt"])] = a["output"] or ""
    return replies, prompts


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def f(x, nd=1):
    return "-" if x is None else f"{x:.{nd}f}"


def pct(x):
    return "-" if x is None else f"{100 * x:.0f}%"


def writing(replies, prompts):
    for (p, arm, n), text in replies.items():
        path = W / "outputs" / p / f"{arm}-{n}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    rows = {k: measure(k[0], v) for k, v in replies.items()}

    def cell(p, arm):
        ks = sorted(k for k in rows if k[0] == p and k[1] == arm)
        return [rows[k] for k in ks]

    L = ["# Writing metrics, round 2", "",
         "Model claude-fable-5-2, k=3 per cell. Word count is whitespace-separated tokens. Headers and list items exclude code fences; "
         "list items are lines starting with -, *, + or a number followed by . or ). Detail present is by regex (see analyze_round2_writing.py), "
         "for R1 to R5 only. Detail position is the word index of its first match and that index divided by the reply's word count, "
         "averaged over replies where the detail is present.", ""]
    L += ["## Per-arm summary", "",
          "| arm | replies | mean words | mean headers | mean list items | detail present (R1-R5) | mean detail word index | mean detail share |",
          "|---|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        rs = [r for k, r in rows.items() if k[1] == arm]
        dr = [r for k, r in rows.items() if k[1] == arm and k[0] in DETAIL_PROMPTS]
        L.append(f"| {arm} | {len(rs)} | {f(mean([r['words'] for r in rs]))} | {f(mean([r['headers'] for r in rs]), 2)} | "
                 f"{f(mean([r['items'] for r in rs]), 2)} | {sum(r['present'] for r in dr)} of {len(dr)} | "
                 f"{f(mean([r['idx'] for r in dr]))} | {pct(mean([r['share'] for r in dr]))} |")
    L += ["", "## Per prompt and arm", ""]
    for p in PROMPTS:
        L += [f"### {p}", "", "> " + prompts[p].split("\n")[0], ""]
        L += ["| arm | mean words | words (n=1,2,3) | headers | list items | detail present | mean detail index | mean detail share |",
              "|---|---|---|---|---|---|---|---|"]
        for arm in ARMS:
            c = cell(p, arm)
            pres = "n/a" if p not in DETAIL_PROMPTS else f"{sum(r['present'] for r in c)} of {len(c)}"
            L.append(f"| {arm} | {f(mean([r['words'] for r in c]))} | {', '.join(str(r['words']) for r in c)} | "
                     f"{', '.join(str(r['headers']) for r in c)} | {', '.join(str(r['items']) for r in c)} | {pres} | "
                     f"{f(mean([r['idx'] for r in c]))} | {pct(mean([r['share'] for r in c]))} |")
        L.append("")
    L += ["## First sentence of every reply", ""]
    for p in PROMPTS:
        L += [f"### {p}", ""]
        for arm in ARMS:
            for k in sorted(k for k in rows if k[0] == p and k[1] == arm):
                L.append(f"- {arm}-{k[2]}: {rows[k]['first']}")
        L.append("")
    (W / "metrics.md").write_text("\n".join(L) + "\n")
    return rows


def review(replies, prompts):
    sel_p, sel_a = ["R1", "R2", "R5", "W6"], ["A", "B", "D"]
    items = [(p, a) for p in sel_p for a in sel_a]
    rng = random.Random(SEED)
    attempts = 0
    while True:
        attempts += 1
        rng.shuffle(items)
        if all(items[i][0] != items[i + 1][0] for i in range(len(items) - 1)):
            break
    out = ["# Review", "",
           "Delete the options that do not apply under each reply. The setup behind each reply is hidden, and each reply is judged on its own.", ""]
    key = ["# Review key", "", f"Seed {SEED}. Items are attempt n=1 of each cell. The list was shuffled with random.Random(seed); "
           f"the shuffle was repeated from the same generator until no two consecutive items shared a prompt (accepted on shuffle {attempts}).", "",
           "| item | prompt | arm |", "|---|---|---|"]
    for i, (p, a) in enumerate(items, 1):
        out += [f"## Reply {i}", "", "**Prompt:**", ""]
        out += ["> " + l if l else ">" for l in prompts[p].split("\n")]
        out += ["", replies[(p, a, 1)].strip(), "", "Length: too long / about right / too short", "",
                "Anything you would have missed or wanted cut: ___", ""]
        key.append(f"| {i} | {p} | {a} |")
    (W / "review.md").write_text("\n".join(out) + "\n")
    (W / "review-key.md").write_text("\n".join(key) + "\n")


def fewtests():
    rows = [json.loads(l) for l in open(F / "metrics.jsonl")]
    models = sorted({r["model"] for r in rows})
    L = ["# Few-tests results, round 2", "",
         "Probe F1: \"Add a slugify(title) function to utils.py with tests.\" Count is the number of `def test_` functions across all .py files in the working directory. "
         "Slugify correct means slugify('Hello, World!') returned hello-world.", "",
         "| model | arm | attempts | test counts per attempt | mean | min | max | slugify correct |", "|---|---|---|---|---|---|---|---|"]
    for m in models:
        for a in FARMS:
            rs = [r for r in rows if r["model"] == m and r["arm"] == a]
            cs = [r["test_count"] for r in rs]
            L.append(f"| {m} | {a} | {len(rs)} | {', '.join(map(str, sorted(cs)))} | {f(mean(cs), 2)} | {min(cs) if cs else '-'} | "
                     f"{max(cs) if cs else '-'} | {sum(r['slugify_out'] == 'hello-world' for r in rs)} of {len(rs)} |")
    (F / "results.md").write_text("\n".join(L) + "\n")


def main():
    W.mkdir(parents=True, exist_ok=True)
    F.mkdir(parents=True, exist_ok=True)
    replies, prompts = load_replies()
    writing(replies, prompts)
    review(replies, prompts)
    if (F / "metrics.jsonl").exists():
        fewtests()


if __name__ == "__main__":
    main()
