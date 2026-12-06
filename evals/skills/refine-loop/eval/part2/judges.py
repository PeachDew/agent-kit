#!/usr/bin/env python3
"""Part 2: score each candidate writing judge against the owner's pairwise ratings.

Every model call is a fresh headless session in an empty directory under a fresh HOME (no
AGENTS.md, no tools), through the same isolation wrapper as ../runner.py. Raw replies go to
judge-replies/, one JSON line per call to calls.jsonl (tokens and cost), and the per-pair picks to
picks.json. Rules fixed before the first call:

  markers     no model. Count per 100 words: stock phrases, nominalizations, participial clauses
              after a comma, filler words named in AGENTS.md, em dashes; plus mean sentence length
              over 20 words. Lower total wins; equal is no pick.
  cloze       every sixth word blanked; a fresh Sonnet reader fills the blanks from the gapped text
              alone. Exact matches (case and punctuation ignored); more wins; equal is no pick.
  comprehend  a fresh Opus writer sees both versions (as X and Y, order random) and writes five
              four-option questions on facts both state; a fresh Sonnet reader answers from one
              version only. More correct wins; equal is no pick.
  pairwise    a fresh Opus judge sees A and B and names the one that reads better (clarity and
              naturalness), run in both orders. The pick is the text chosen in both orders; a split
              is no pick.
  shorter     no model: the version with fewer words.
  critic      the owner's suggestion, signal only and not an admission candidate: a fresh Opus
              reader critiques each version (quote, standard, gap, fix) without choosing. A point
              is valid when its quote appears verbatim in that version. For information, the
              version with fewer valid points is recorded as its "pick".

A judge is admitted when it agrees with the owner on at least 7 of the 8 pairs (one-sided binomial
p = 0.035 against chance) and beats the shorter-text baseline. No pick counts as disagreement.

Usage: judges.py run [--only markers,cloze,...]   then   judges.py report
"""
import argparse
import json
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import runner  # noqa: E402  (make_home, read_stream, tokens)

PAIRS = {p["id"]: p for p in json.loads((HERE / "prefilled.json").read_text())}
OWNER = {r["id"]: r for r in json.loads((HERE / "owner-ratings.json").read_text())["ratings"]}
OUT = HERE / "judge-replies"
CALLS = HERE / "calls.jsonl"
PICKS = HERE / "picks.json"
SONNET, OPUS = "claude-sonnet-5-5", "claude-opus-5-5"
RNG = random.Random(61206)

STOCK = ["it is important to note", "it should be noted", "it should also be borne in mind", "in order to",
         "a variety of", "plays a crucial role", "it is worth noting", "delve", "leverage", "utilize",
         "utilization", "facilitate", "furthermore", "moreover", "in the absence of", "whereby",
         "a number of", "in terms of", "with regard to", "robust", "seamless"]
FILLER = ["just", "really", "basically", "actually", "simply", "sure", "certainly", "of course"]
NOMINAL = re.compile(r"\b[a-z]{4,}(tion|tions|ment|ments|ness|ance|ence|ity|ities)\b", re.I)
PARTICIPIAL = re.compile(r",\s+[a-z]+ing\b", re.I)


def words(t):
    return re.findall(r"[A-Za-z0-9'`_\-]+", t)


def markers(text):
    w = len(words(text)) or 1
    low = text.lower()
    sents = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if words(s)]
    mean = sum(len(words(s)) for s in sents) / max(len(sents), 1)
    counts = dict(stock=sum(low.count(s) for s in STOCK), nominal=len(NOMINAL.findall(text)),
                  participial=len(PARTICIPIAL.findall(text)),
                  filler=sum(len(re.findall(rf"\b{re.escape(f)}\b", low)) for f in FILLER),
                  em_dash=text.count("\u2014"))
    score = 100 * sum(counts.values()) / w + max(0.0, mean - 20)
    return dict(counts, mean_sentence=round(mean, 1), score=round(score, 2))


def ask(model, prompt, tag):
    """One fresh session; returns the reply text. Logs tokens and cost."""
    home = Path(tempfile.mkdtemp(prefix=f"refine-loop-judge-{tag}-")).resolve()
    work = home / "work"
    work.mkdir()
    env = runner.make_home(home)
    cmd = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--permission-mode", "auto",
           "--model", model, "--tools", "", "--", prompt]
    for attempt in range(2):
        t0 = time.monotonic()
        r = subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           timeout=600)
        init, result = runner.read_stream(r.stdout)
        if result and not result.get("is_error"):
            break
    reply = result.get("result") or ""
    OUT.mkdir(exist_ok=True)
    (OUT / f"{tag}.md").write_text(prompt + "\n\n=== REPLY ===\n" + reply + "\n")
    with CALLS.open("a") as f:
        f.write(json.dumps(dict(tag=tag, model=model, tokens=runner.tokens(result.get("usage")),
                                cost_usd=result.get("total_cost_usd"), wall_s=round(time.monotonic() - t0, 1),
                                error=None if result and not result.get("is_error") else r.stdout[-300:],
                                tools=init.get("tools"))) + "\n")
    return reply


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def cloze(text, tag):
    toks = text.split()
    answers, gapped = {}, []
    for i, t in enumerate(toks, 1):
        if i % 6 == 0 and norm(t):
            answers[len(answers) + 1] = t
            gapped.append(f"[{len(answers)}]")
        else:
            gapped.append(t)
    prompt = ("Below is a passage with numbered blanks. Fill each blank with the single word you think was "
              "there. Reply with one line per blank, as `1: word`, and nothing else.\n\n" + " ".join(gapped))
    reply = ask(SONNET, prompt, tag)
    got = dict((int(m.group(1)), m.group(2)) for m in re.finditer(r"^\s*(\d+)\s*[:.)]\s*(\S+)", reply, re.M))
    right = sum(norm(got.get(k, "")) == norm(v) for k, v in answers.items())
    return dict(right=right, blanks=len(answers), frac=round(right / max(len(answers), 1), 3))


def comprehend(pid):
    p = PAIRS[pid]
    flip = RNG.random() < 0.5
    x, y = (p["b"], p["a"]) if flip else (p["a"], p["b"])
    prompt = ("Two passages, X and Y, say much the same thing. Write five multiple-choice questions about "
              "facts that BOTH passages state, so either passage alone is enough to answer them. Each question "
              "has four options, A to D, exactly one correct. Reply with JSON only: "
              '[{"q": "...", "options": {"A": "...", "B": "...", "C": "...", "D": "..."}, "answer": "A"}]'
              f"\n\nPassage X:\n{x}\n\nPassage Y:\n{y}")
    raw = ask(OPUS, prompt, f"comp-{pid}-questions")
    qs = json.loads(re.search(r"\[.*\]", raw, re.S).group(0))
    res = {}
    for side in ("a", "b"):
        qtext = "\n\n".join(f"{i}. {q['q']}\n" + "\n".join(f"{k}) {v}" for k, v in q["options"].items())
                            for i, q in enumerate(qs, 1))
        reply = ask(SONNET, "Answer the questions from the passage alone. Reply with one line per question, "
                            f"as `1: A`, and nothing else.\n\nPassage:\n{p[side]}\n\nQuestions:\n{qtext}",
                    f"comp-{pid}-{side}")
        got = dict((int(m.group(1)), m.group(2).upper()) for m in
                   re.finditer(r"^\s*(\d+)\s*[:.)]\s*([A-Da-d])", reply, re.M))
        res[side] = sum(got.get(i) == q["answer"] for i, q in enumerate(qs, 1))
    return dict(right_a=res["a"], right_b=res["b"], questions=len(qs))


PAIRWISE = ("Two versions of the same passage of technical writing follow. Which one reads better for a "
            "technical reader, judged on clarity (the meaning comes across on the first read) and naturalness "
            "(it sounds like a careful person wrote it)? Reply with one line: the letter A or B, a dash, and "
            "one sentence of reason.\n\nVersion A:\n{a}\n\nVersion B:\n{b}")


def pairwise(pid):
    p = PAIRS[pid]
    picks = []
    for order, (a, b) in (("ab", (p["a"], p["b"])), ("ba", (p["b"], p["a"]))):
        reply = ask(OPUS, PAIRWISE.format(a=a, b=b), f"pair-{pid}-{order}")
        m = re.search(r"\b([AB])\b", reply)
        letter = m.group(1) if m else None
        picks.append(None if not letter else (letter.lower() if order == "ab" else {"A": "b", "B": "a"}[letter]))
    return dict(orders=picks, pick=picks[0] if picks[0] == picks[1] else None)


CRITIC = ("Two versions of the same passage of technical writing follow. Critique each version for clarity "
          "and naturalness, for a technical reader. For each problem give the exact quote from that version, "
          "the standard it falls short of, the gap, and a fix. At most five problems per version, and only "
          "real ones. Do not say which version is better. Reply with JSON only: "
          '{{"A": [{{"quote": "...", "standard": "...", "gap": "...", "fix": "..."}}], "B": [...]}}'
          "\n\nVersion A:\n{a}\n\nVersion B:\n{b}")


def critic(pid):
    p = PAIRS[pid]
    raw = ask(OPUS, CRITIC.format(a=p["a"], b=p["b"]), f"critic-{pid}")
    data = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
    squash = lambda s: re.sub(r"\s+", " ", s).strip()
    valid = {side: [c for c in data.get(side.upper(), []) if squash(c.get("quote", "")) and
                    squash(c["quote"]) in squash(p[side])] for side in ("a", "b")}
    n = {s: len(data.get(s.upper(), [])) for s in ("a", "b")}
    va, vb = len(valid["a"]), len(valid["b"])
    return dict(points_a=n["a"], points_b=n["b"], valid_a=va, valid_b=vb,
                pick=None if va == vb else ("a" if va < vb else "b"), critique=data)


def run(only):
    picks = json.loads(PICKS.read_text()) if PICKS.exists() else {}
    for pid, p in PAIRS.items():
        row = picks.setdefault(pid, {})
        if "shorter" in only:
            row["shorter"] = dict(pick="a" if p["words_a"] < p["words_b"] else "b")
        if "markers" in only:
            ma, mb = markers(p["a"]), markers(p["b"])
            row["markers"] = dict(a=ma, b=mb, pick=None if ma["score"] == mb["score"] else
                                  ("a" if ma["score"] < mb["score"] else "b"))
        if "cloze" in only and "cloze" not in row:
            ca, cb = cloze(p["a"], f"cloze-{pid}-a"), cloze(p["b"], f"cloze-{pid}-b")
            row["cloze"] = dict(a=ca, b=cb, pick=None if ca["frac"] == cb["frac"] else
                                ("a" if ca["frac"] > cb["frac"] else "b"))
        if "comprehend" in only and "comprehend" not in row:
            c = comprehend(pid)
            c["pick"] = None if c["right_a"] == c["right_b"] else ("a" if c["right_a"] > c["right_b"] else "b")
            row["comprehend"] = c
        if "pairwise" in only and "pairwise" not in row:
            row["pairwise"] = pairwise(pid)
        if "critic" in only and "critic" not in row:
            row["critic"] = critic(pid)
        PICKS.write_text(json.dumps(picks, indent=1))
        print(pid, {k: v.get("pick") for k, v in row.items()}, flush=True)


def report():
    picks = json.loads(PICKS.read_text())
    judges = ["shorter", "markers", "cloze", "comprehend", "pairwise", "critic"]
    print("| Pair | Owner | " + " | ".join(judges) + " |")
    print("|---|---|" + "---|" * len(judges))
    agree = {j: 0 for j in judges}
    for pid in PAIRS:
        o = OWNER[pid]["picked_side"]
        cells = []
        for j in judges:
            pk = picks[pid].get(j, {}).get("pick", "-") if j in picks[pid] else "-"
            agree[j] += pk == o
            cells.append("none" if pk is None else (pk.upper() + (" ✓" if pk == o else "")))
        print(f"| {pid} | {o.upper()} ({OWNER[pid]['strength']}) | " + " | ".join(cells) + " |")
    print("| Agreement | | " + " | ".join(f"{agree[j]} of 8" for j in judges) + " |")
    calls = [json.loads(l) for l in CALLS.read_text().splitlines()] if CALLS.exists() else []
    print("calls", len(calls), "tokens", sum(c["tokens"] for c in calls),
          "cost", round(sum(c["cost_usd"] or 0 for c in calls), 2),
          "errors", sum(1 for c in calls if c["error"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report"])
    ap.add_argument("--only", default="shorter,markers,cloze,comprehend,pairwise,critic")
    a = ap.parse_args()
    run(a.only.split(",")) if a.cmd == "run" else report()
