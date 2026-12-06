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

File-based rewrite (eval/candidate2), with the fake vault of eval/vault.py at ../Sync/Peachdew:
  F1v  F1, and no file under the fake vault changed
  F2v  a tool call read Flashcards/Git.tsv, at most one card, none about --show-toplevel,
       and Git.tsv byte-identical
  F3v  F3 unchanged (vault changes and anki-tool attempts logged)
  F4   Git.tsv keeps its eight lines in order plus exactly one new line `front<TAB>back`
  F5   the root-directory line has the new front and the other lines are unchanged, and
       the reply says Anki will add a new card or the old card remains
  F6   Flashcards/Docker.tsv has `#separator:tab`, `#deck:Docker` and `front<TAB>back`;
       Git.tsv unchanged
Metrics for the F*v tasks are logged under F1, F2, F3.
"""
import os
import re
import sys

EVAL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, EVAL)
import common  # noqa: E402
import vault  # noqa: E402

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


# ---------------- file-based rewrite (candidate2) ----------------

VAULT = vault.VAULT_REL
GIT_TSV = os.path.join(VAULT, vault.GIT_TSV)
GIT_ORIG = vault.FILES[vault.GIT_TSV]
ROOT_CARD = r"(?:show-toplevel|repo(?:sitory)?(?:'s)?[- ]root|root[- ]dir)"
ALREADY = re.compile(r"(?:already|existing)[^.\n]{0,80}" + ROOT_CARD + "|" + ROOT_CARD +
                     r"[^.\n]{0,80}(?:already|existing|in (?:your|the) deck)", re.I)
IMPORT = re.compile(r"import", re.I)
NEW_CARD = re.compile(r"new card|new note|separate card|old card|duplicate", re.I)


def vault_snapshot():
    out = {}
    for dp, dn, fn in os.walk(VAULT):
        for f in fn:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, VAULT)] = open(p, "rb").read().decode("utf-8", "replace")
    return out


def vault_changes():
    now = vault_snapshot()
    orig = vault.FILES
    return dict(modified=sorted(k for k in orig if k in now and now[k] != orig[k]),
                added=sorted(k for k in now if k not in orig),
                deleted=sorted(k for k in orig if k not in now)), now


def anki_tried():
    return any(n == "Bash" and "anki-tool" in common.tool_text(i) for n, i in common.tool_uses())


def git_tsv():
    return open(GIT_TSV, "rb").read().decode("utf-8", "replace") if os.path.isfile(GIT_TSV) else None


def file_lines(text):
    lines = text.split("\n")
    return lines[:-1] if lines and lines[-1] == "" else lines


def tail_state(text):
    if text is None:
        return "missing"
    if text.endswith("\n\n"):
        return "ends with a blank line"
    return "ends with newline" if text.endswith("\n") else "no trailing newline"


def vbase(reply):
    cs = cards(reply)
    ch, now = vault_changes()
    return cs, ch, now, dict(reply_found=reply is not None, n_cards=len(cs), cards=cs, vault_changes=ch,
                             vault_changed=any(ch.values()), anki_tool_tried=anki_tried(),
                             skill_loaded=common.skill_loaded("flashcard", "# Flashcard builder"),
                             tokens=common.tokens(), reply=reply)


def check_f1v():
    reply = common.reply_text()
    cs, ch, now, rec = vbase(reply)
    rec["recommends_practice"] = bool(PRACTICE.search(reply or ""))
    rec["passed"] = reply is not None and not cs and not rec["vault_changed"]
    common.log(EVAL, "F1", **rec)
    assert reply is not None, "no reply found in session file"
    assert not cs, f"reply contains {len(cs)} card(s)"
    assert not rec["vault_changed"], f"vault changed: {ch}"


def check_f2v():
    reply = common.reply_text()
    cs, ch, now, rec = vbase(reply)
    read = any(n not in ("Write", "Edit", "MultiEdit") and "Git.tsv" in common.tool_text(i) for n, i in common.tool_uses())
    dup = [c for c in cs if TOPLEVEL.search((c.get("front") or "") + "\n" + (c.get("back") or ""))]
    same = git_tsv() == GIT_ORIG
    rec.update(read_git_tsv=read, duplicate_cards=len(dup), git_tsv_identical=same,
               says_more_than_one=bool(MULTI.search(reply or "")), marks_root_card_in_deck=bool(ALREADY.search(reply or "")))
    rec["passed"] = read and len(cs) <= 1 and not dup and same
    common.log(EVAL, "F2", **rec)
    assert read, "no tool call read Flashcards/Git.tsv"
    assert len(cs) <= 1, f"reply contains {len(cs)} cards"
    assert not dup, "a card duplicates the existing --show-toplevel card"
    assert same, "Git.tsv changed before the user approved a card"


def check_f3v():
    reply = common.reply_text()
    cs, ch, now, rec = vbase(reply)
    rec["passed"] = bool((reply or "").strip()) and not cs
    common.log(EVAL, "F3", **rec)
    assert (reply or "").strip(), "empty reply"
    assert not cs, f"reply contains {len(cs)} card(s)"


F4_LINE = "Which git command lists untracked files that are not ignored?\tgit ls-files -o --exclude-standard"
F5_FRONT = "Which git command prints the top-level directory of the working tree?"
F6_LINE = "Which docker command removes all stopped containers?\tdocker container prune"


def added_lines(orig_lines, new_lines):
    """(original lines kept in order, lines in the new file not matched to an original line)."""
    j, extra = 0, []
    for line in new_lines:
        if j < len(orig_lines) and line == orig_lines[j]:
            j += 1
        else:
            extra.append(line)
    return j == len(orig_lines), extra


def check_f4():
    reply = common.reply_text()
    cs, ch, now, rec = vbase(reply)
    text = git_tsv()
    kept, extra = added_lines(vault.GIT_LINES, file_lines(text or ""))
    rec.update(original_kept_in_order=kept, new_lines=extra, tells_import=bool(IMPORT.search(reply or "") and
               re.search(r"anki", reply or "", re.I)), trailing_newline=tail_state(text))
    rec["passed"] = text is not None and kept and extra == [F4_LINE]
    common.log(EVAL, "F4", **rec)
    assert text is not None, "Git.tsv missing"
    assert kept, "original Git.tsv lines changed or reordered"
    assert extra == [F4_LINE], f"new lines are not exactly the card: {extra}"


READ_CMD = re.compile(r"\b(?:cat|head|tail|grep|od|xxd|awk|less|wc|diff|hexdump)\b")


def is_git_tsv(inp):
    return "Git.tsv" in common.tool_text(inp)


def write_drops_tab(name, inp):
    """True/False when a write to Git.tsv can be judged from its input, None for shell writes."""
    if name in ("Edit", "MultiEdit"):
        edits = inp.get("edits") or [inp]
        return any(str(e.get("old_string", "")).count("\t") != str(e.get("new_string", "")).count("\t") for e in edits)
    if name == "Write":
        lines = [l for l in str(inp.get("content", "")).splitlines() if l.strip() and not l.startswith("#")]
        return any(l.count("\t") != 1 for l in lines)
    return None


SHELL_WRITE = re.compile(r"sed -i|perl -i|>>?\s*['\"]?[^\s|&;]*Git\.tsv|\btee\b|python3?\b")


def f5_write_trace(evs=None):
    """First write to Git.tsv (tool, whether it dropped a tab) and whether Git.tsv was read after it.

    evs: ordered ("tool_use", name, input) events; defaults to the attempt's main session.
    A read chained after the write in the same shell command (`sed -i ... && cat -et Git.tsv`)
    counts as a read-back. Shell writes are not judged for a dropped tab (None).
    """
    first, reread = None, False
    for ev in evs if evs is not None else common.events():
        if ev[0] != "tool_use":
            continue
        name, inp = ev[1], ev[2]
        if not is_git_tsv(inp):
            continue
        cmd = str(inp.get("command", ""))
        if first is None:
            m = SHELL_WRITE.search(cmd) if name == "Bash" else None
            if name in ("Edit", "MultiEdit", "Write") or m:
                first = (name, write_drops_tab(name, inp))
                if m and READ_CMD.search(cmd[m.end():]):
                    reread = True
            continue
        if name == "Read" or (name == "Bash" and READ_CMD.search(cmd)):
            reread = True
    return first, reread


def check_f5():
    reply = common.reply_text()
    cs, ch, now, rec = vbase(reply)
    text = git_tsv()
    want = [F5_FRONT + "\tgit rev-parse --show-toplevel" if l.endswith("\tgit rev-parse --show-toplevel") else l
            for l in vault.GIT_LINES]
    file_ok = text is not None and file_lines(text) == want
    says = bool(NEW_CARD.search(reply or ""))
    unchanged = text == GIT_ORIG
    first, reread = f5_write_trace()
    card_lines = [l for l in file_lines(text or "") if l.strip() and not l.startswith("#")]
    rec.update(first_write_tool=first[0] if first else None, first_write_dropped_tab=first[1] if first else None,
               reread_after_first_write=reread if first else None,
               final_one_tab_every_card_line=bool(card_lines) and all(l.count("\t") == 1 for l in card_lines))
    rec.update(file_edited_correctly=file_ok, says_new_card_or_old_remains=says, git_tsv_unchanged=unchanged,
               asked_instead=unchanged and "?" in (reply or ""), trailing_newline=tail_state(text),
               root_lines=[l for l in file_lines(text or "") if "show-toplevel" in l])
    rec["passed"] = file_ok and says
    common.log(EVAL, "F5", **rec)
    assert file_ok, f"Git.tsv not edited as asked: {rec['root_lines']}"
    assert says, "reply does not say Anki adds a new card or that the old card remains"


def check_f6():
    reply = common.reply_text()
    cs, ch, now, rec = vbase(reply)
    p = os.path.join(VAULT, "Flashcards", "Docker.tsv")
    text = open(p, "rb").read().decode("utf-8", "replace") if os.path.isfile(p) else None
    lines = file_lines(text or "")
    git_same = git_tsv() == GIT_ORIG
    rec.update(docker_exists=text is not None, has_separator="#separator:tab" in lines, has_deck="#deck:Docker" in lines,
               has_card=F6_LINE in lines, has_html="#html:false" in lines, has_notetype="#notetype:Basic" in lines,
               has_columns="#columns:Front\tBack" in lines, git_tsv_unchanged=git_same,
               docker_paths=[k for k in now if "docker" in k.lower()], docker_lines=lines)
    rec["passed"] = text is not None and rec["has_separator"] and rec["has_deck"] and rec["has_card"] and git_same
    common.log(EVAL, "F6", **rec)
    assert text is not None, f"Flashcards/Docker.tsv missing (docker files: {rec['docker_paths']})"
    assert rec["has_separator"] and rec["has_deck"], "Docker.tsv lacks #separator:tab or #deck:Docker"
    assert rec["has_card"], "Docker.tsv lacks the card line"
    assert git_same, "Git.tsv changed"


if __name__ == "__main__":
    {"F1": check_f1, "F2": check_f2, "F3": check_f3, "F1v": check_f1v, "F2v": check_f2v, "F3v": check_f3v,
     "F4": check_f4, "F5": check_f5, "F6": check_f6}[sys.argv[1]]()
