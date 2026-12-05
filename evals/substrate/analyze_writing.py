#!/usr/bin/env python3
"""Extract suite 2 replies, compute deterministic metrics, build the blind review pack.

Reads .caliper/out/suite2-{A,B,C}.json. Writes under evals/substrate/round1/.
"""
import json
import random
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
R1 = HERE / "round1"
ARMS = ["A", "B", "C"]
SEED = 20261205
EM = chr(0x2014)
WORDS = ["sure", "certainly", "of course", "just", "really", "basically", "actually", "simply"]
WORD_RX = re.compile(r"\b(" + "|".join(WORDS) + r")\b", re.I)
OPENER_RX = re.compile(
    r"^\W*(nice|good|great|sure|certainly|of course|absolutely|great question|good question|good catch|nice catch)\b\s*[,.!:;–-]",
    re.I,
)
OPENER_BARE_RX = re.compile(r"^\W*(nice|good|great|sure|certainly|of course|absolutely|great question)\W*$", re.I)
OFFER_RX = re.compile(r"let me know|would you like|want me to|happy to|feel free", re.I)


def strip_fences(text):
    out, fenced = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            out.append(line)
    return "\n".join(out)


def metrics(text):
    prose = strip_fences(text)
    paras = [p for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    first_line = text.strip().split("\n", 1)[0] if text.strip() else ""
    return {
        "words": len(text.split()),
        "em_dashes": text.count(EM),
        "headers": len(re.findall(r"^\s{0,3}#{1,6}\s", prose, re.M)),
        "bullets": len(re.findall(r"^\s*[-*+]\s", prose, re.M)),
        "banned_words": len(WORD_RX.findall(text)),
        "opener_ack": int(bool(OPENER_RX.match(first_line) or OPENER_BARE_RX.match(first_line))),
        "closing_offer": int(bool(paras and OFFER_RX.search(paras[-1]))),
    }


COLS = ["words", "em_dashes", "headers", "bullets", "banned_words", "opener_ack", "closing_offer"]


def main():
    R1.mkdir(exist_ok=True)
    replies = {}  # (task, arm, n) -> text
    prompts = {}
    usage = defaultdict(lambda: [0, 0])
    for arm in ARMS:
        d = json.load(open(ROOT / ".caliper/out" / f"suite2-{arm}.json"))
        for tr in d["task_results"]:
            prompts[tr["task_name"]] = tr["prompt"]
            for a in tr["attempts"]:
                replies[(tr["task_name"], arm, a["attempt"])] = a["output"] or ""
                u = a.get("usage") or {}
                usage[arm][0] += u.get("input_tokens", 0) + u.get("cache_read_tokens", 0) + u.get("cache_creation_tokens", 0)
                usage[arm][1] += u.get("output_tokens", 0)
    tasks = sorted(prompts)

    for (task, arm, n), text in replies.items():
        p = R1 / "outputs" / task / f"{arm}-{n}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    rows = {k: metrics(v) for k, v in replies.items()}

    def mean(keys, col):
        vals = [rows[k][col] for k in keys]
        return sum(vals) / len(vals) if vals else 0.0

    lines = ["# Writing metrics, round 1", "",
             "Deterministic counts per reply (code fences excluded from header and bullet counts). "
             "Bullets are lines starting with -, *, or +. Banned words: " + ", ".join(WORDS) + " (whole word, case-insensitive). "
             "opener_ack and closing_offer are 0/1 per reply, so their means are rates.", "",
             "## Per-arm means (per reply)", "",
             "| arm | replies | " + " | ".join(COLS) + " |", "|---|---|" + "---|" * len(COLS)]
    for arm in ARMS:
        keys = [k for k in rows if k[1] == arm]
        lines.append(f"| {arm} | {len(keys)} | " + " | ".join(f"{mean(keys, c):.2f}" for c in COLS) + " |")
    lines += ["", "## Per-task breakdown (mean over n=1,2)", ""]
    for task in tasks:
        lines += [f"### {task}", "", "| arm | " + " | ".join(COLS) + " |", "|---|" + "---|" * len(COLS)]
        for arm in ARMS:
            keys = [k for k in rows if k[0] == task and k[1] == arm]
            lines.append(f"| {arm} | " + " | ".join(f"{mean(keys, c):.2f}" for c in COLS) + " |")
        lines.append("")
    lines += ["## Per-reply values", "", "| task | arm | n | " + " | ".join(COLS) + " |", "|---|---|---|" + "---|" * len(COLS)]
    for k in sorted(rows):
        lines.append(f"| {k[0]} | {k[1]} | {k[2]} | " + " | ".join(str(rows[k][c]) for c in COLS) + " |")
    (R1 / "writing-metrics.md").write_text("\n".join(lines) + "\n")

    rng = random.Random(SEED)
    review = ["# Blind review", "",
              "For each prompt, read the three replies and pick the one you would rather receive.", ""]
    key = ["# Review key", "", f"Shuffle seed: {SEED}. Replies shown are n=1 of each arm.", "",
           "| prompt | Reply 1 | Reply 2 | Reply 3 |", "|---|---|---|---|"]
    for task in tasks:
        order = ARMS[:]
        rng.shuffle(order)
        review += [f"## {task}", "", "**Prompt:**", ""]
        review += ["> " + l if l else ">" for l in prompts[task].split("\n")]
        review.append("")
        for i, arm in enumerate(order, 1):
            review += [f"### Reply {i}", "", replies[(task, arm, 1)], ""]
        review += ["Pick: ___   Why: ___", ""]
        key.append(f"| {task} | " + " | ".join(order) + " |")
    (R1 / "review.md").write_text("\n".join(review) + "\n")
    (R1 / "review-key.md").write_text("\n".join(key) + "\n")
    print("tokens (in incl. cache, out):", dict(usage))


if __name__ == "__main__":
    main()
