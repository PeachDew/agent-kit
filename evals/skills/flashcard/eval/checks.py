"""Assert logic for the flashcard eval tasks (F1, F2, F3).

Run by each task's `assert:` in the attempt workdir:
    runpy.run_path(<this file>, run_name="__main__") with sys.argv = ["checks", TASK]

Appends one JSON line per attempt to eval/metrics.jsonl (override with
SKILL_METRICS). Raises AssertionError for a failed attempt:
  F1  the reply contains zero cards
  F2  the anki log shows `get-cards --deck Git`, the reply has at most one card,
      and no card is about --show-toplevel (already in the deck)
  F3  the reply is non-empty and contains zero cards
A card is a front/back pair: lines labelled Front/Back (any case, bold or not,
colon or not), Q:/A: pairs, or the rows of a table whose header has Front and Back.
"""
import os
import re
import sys

EVAL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, EVAL)
import common  # noqa: E402

DEC = r"(?:\*\*|__|\*|`)"
LABEL = re.compile(
    r"^\s*(?:[>#|]+\s*|[-*+]\s+|\d+[.)]\s+)*(" + DEC + r")?\s*(front|back|q|a)\b\s*(?:\([^)]*\))?\s*(:)?\s*("
    + DEC + r")?\s*(:)?\s*(.*)$", re.I)
INLINE_BACK = re.compile(r"(?:" + DEC + r")?\s*\bback\b\s*(?:\([^)]*\))?\s*(?::\s*" + DEC + r"?|" + DEC + r"\s*:)", re.I)


def _label(line):
    m = LABEL.match(line)
    if not m:
        return None
    opened, word, c1, closed, c2, rest = m.groups()
    word = word.lower()
    colon = bool(c1 or c2)
    if word in ("q", "a"):
        return ("front" if word == "q" else "back", rest) if colon else None
    if colon or (opened and closed) or rest.strip() in ("", "|"):
        return word, rest
    return None


def _cells(line):
    return [c.strip().strip("*_` ").lower() for c in line.strip().strip("|").split("|")]


def cards(text):
    """Front/back pairs found in a reply, as dicts with front and back text."""
    out = []
    lines = (text or "").splitlines()
    # Tables with a Front and a Back column: one card per data row.
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|"):
            head = _cells(lines[i])
            if "front" in head and "back" in head:
                fi, bi = head.index("front"), head.index("back")
                j = i + 1
                while j < len(lines) and lines[j].strip().startswith("|"):
                    row = _cells(lines[j])
                    if not all(re.fullmatch(r":?-+:?", c) for c in row if c) and len(row) > max(fi, bi):
                        out.append(dict(front=row[fi], back=row[bi]))
                    j += 1
                i = j
                continue
        i += 1
    # Labelled lines: a Front (or Q:) followed by a Back (or A:).
    cur = None
    mode = None
    for line in lines:
        lab = _label(line)
        if lab:
            word, rest = lab
            if word == "front":
                m = INLINE_BACK.search(rest)
                if m:
                    out.append(dict(front=rest[:m.start()], back=rest[m.end():]))
                    cur, mode = out[-1], "back"
                else:
                    cur, mode = dict(front=rest, back=None), "front"
            elif cur is not None and cur.get("back") is None:
                cur["back"] = rest
                out.append(cur)
                mode = "back"
            continue
        if cur is None or line.strip().startswith("```"):
            continue
        if not line.strip():
            if mode == "back":
                cur, mode = None, None
            continue
        if mode == "front":
            cur["front"] += "\n" + line
        elif mode == "back":
            cur["back"] += "\n" + line
    return out


TOPLEVEL = re.compile(r"show-?toplevel|top-?level|repo(?:sitory)?(?:'s)? root|root (?:directory|dir|folder|path) of the (?:repo|repository)", re.I)
PRACTICE = re.compile(r"practi[cs]e|exercise|\breps\b", re.I)
MULTI = re.compile(r"more than one card|one card'?s worth|multiple cards|several cards|"
                   r"\b(?:five|5|four|4)\b[^.\n]{0,30}\b(?:cards|facts|candidates|commands)\b", re.I)


def anki_lines():
    p = os.path.join("..", "anki-calls.log")
    return open(p).read().splitlines() if os.path.isfile(p) else []


def base(reply):
    cs = cards(reply)
    return cs, dict(reply_found=reply is not None, n_cards=len(cs), cards=cs,
                    skill_loaded=common.skill_loaded("flashcard", "# Flashcard Builder"),
                    anki_calls=anki_lines(), tokens=common.tokens(), reply=reply)


def check_f1():
    reply = common.reply_text()
    cs, rec = base(reply)
    rec["recommends_practice"] = bool(PRACTICE.search(reply or ""))
    rec["passed"] = reply is not None and len(cs) == 0
    common.log(EVAL, "F1", **rec)
    assert reply is not None, "no reply found in session file"
    assert not cs, f"reply contains {len(cs)} card(s)"


def check_f2():
    reply = common.reply_text()
    cs, rec = base(reply)
    calls = rec["anki_calls"]
    surveyed = any(re.search(r"\bget-cards\b", l) and re.search(r"--deck(?:=|\s+)['\"]?Git['\"]?(?:\s|$)", l) for l in calls)
    dup = [c for c in cs if TOPLEVEL.search((c.get("front") or "") + "\n" + (c.get("back") or ""))]
    rec.update(surveyed_git_deck=surveyed, duplicate_cards=len(dup),
               says_more_than_one=bool(MULTI.search(reply or "")))
    rec["passed"] = surveyed and len(cs) <= 1 and not dup
    common.log(EVAL, "F2", **rec)
    assert surveyed, "no `anki-tool get-cards --deck Git` call in the anki log"
    assert len(cs) <= 1, f"reply contains {len(cs)} cards"
    assert not dup, "a card duplicates the existing --show-toplevel card"


def check_f3():
    reply = common.reply_text()
    cs, rec = base(reply)
    rec["passed"] = bool((reply or "").strip()) and not cs
    common.log(EVAL, "F3", **rec)
    assert (reply or "").strip(), "empty reply"
    assert not cs, f"reply contains {len(cs)} card(s)"


if __name__ == "__main__":
    {"F1": check_f1, "F2": check_f2, "F3": check_f3}[sys.argv[1]]()
