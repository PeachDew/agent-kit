"""Parse a test-review reply into the test names it marks for a cut or a change.

A name counts as flagged only where the reply marks it so: a line or table row
naming it carries cut/change wording and no keep wording, or, when the line is
neutral, the section heading above it (or the block under it) is a cut/change
one. A name mentioned only in a keep section, or on a line that calls it fine,
is not flagged. In a list item or a "name: reason" line, only the names before
the first separator are the subject; names after it are references.

score(reply, key) returns recall over the planted problems and the sound tests
falsely flagged, with the deciding line for each mentioned name.
"""
import fnmatch
import re

NAME_TOKEN = re.compile(r"test_[A-Za-z0-9_*{},.…]*[A-Za-z0-9_*}…]")
SUFFIX_TOKEN = re.compile(r"(?<![\w.])(_[a-z][a-z0-9_]*[a-z0-9])\b")
KEEP = re.compile(
    r"\b(keep|keeps|kept|keeper|fine|sound|solid|unchanged|as[- ]is|well[- ]written|well[- ]formed|"
    r"no[- ]change|nothing to change|no issues?|no problems?|worth keeping|leave (it|them|alone))\b", re.I)
FLAG = re.compile(
    r"\b(cut|cuts|delete|deleted|remove|removed|drop|dropped|change|changed|changes|rewrite|rewritten|"
    r"fix|fixed|replace|replaced|merge|merged|collapse|consolidate|combine|parametri[sz]e[ds]?|"
    r"parametri[sz]ation|split|rename|tighten|strengthen|tautolog\w*|problem\w*|issues?|"
    r"convert|redundant|useless|worthless|brittle|weak|flaw\w*|smell\w*|bug\w*|leak\w*)\b", re.I)
# Phrases that contain a flag word but mean keep.
NEGATED = re.compile(
    r"\b(no|without|nothing to|don'?t|do not|doesn'?t|does not|needs? no|need not|not)\s+"
    r"(\w+\s+){0,2}?(changes?|changing|fix(es|ing)?|issues?|problems?|cut(ting)?|rewrite|removal|edits?)\b", re.I)
HEADING_MD = re.compile(r"^\s{0,3}#{1,6}\s+(.*)$")
LIST_MARK = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
SEPARATORS = re.compile(r"\s[\u2014\u2013-]\s|:\s|:$|;\s|\u2192|->|\.\s")


def _polarity(text):
    """'flag', 'keep', or None when the text is neutral or mixed."""
    t = NEGATED.sub(" fine ", text)
    k, f = bool(KEEP.search(t)), bool(FLAG.search(t))
    if f and not k:
        return "flag"
    if k and not f:
        return "keep"
    return None


def _expand(token, names):
    tok = token.rstrip(".,")
    if tok in names:
        return [tok]
    if "{" in tok and "}" in tok:
        pre, rest = tok.split("{", 1)
        alts, post = rest.split("}", 1)
        out = []
        for a in alts.split(","):
            out += _expand(pre + a.strip() + post, names)
        return out
    pat = tok.replace("…", "*").replace("...", "*")
    if "*" in pat:
        return [n for n in names if fnmatch.fnmatchcase(n, pat)]
    return []


def _names_in(text, names):
    found = []
    for m in NAME_TOKEN.finditer(text):
        for n in _expand(m.group(0), names):
            if n not in found:
                found.append(n)
    # Suffix shorthand after a full name: "test_phone_spaces, `_dashes`".
    if found:
        for m in SUFFIX_TOKEN.finditer(text):
            suffix = m.group(1)
            for n in names:
                prefix = n[: -len(suffix)]
                if (n not in found and n.endswith(suffix) and len(prefix) > len("test_")
                        and any(f.startswith(prefix) for f in found)):
                    found.append(n)
    return found


def _strip_names(text):
    return NAME_TOKEN.sub(" ", text)


def _heading(line, names):
    """Heading text if the line is a heading with no test name, else None."""
    m = HEADING_MD.match(line)
    if m:
        return None if _names_in(m.group(1), names) else m.group(1)
    s = LIST_MARK.sub("", line).strip()
    plain = s.strip("*_` ").rstrip(":").strip("*_ ")
    if not s or _names_in(s, names):
        return None
    bold = re.fullmatch(r"(\*\*|__)[^*_]+(\*\*|__):?", s) is not None
    colon = s.endswith(":") and len(s) <= 80
    if (bold or colon) and len(plain) <= 80:
        return plain
    return None


LABEL = re.compile(r"^\s*(?:\*\*|__)?([A-Za-z][^*_`:|]{0,40}?)(?::\s*(?:\*\*|__)|(?:\*\*|__):|:)\s+")
ACTION = re.compile(r"^\W*(merge|combine|collapse|consolidate|fold|parametri[sz]e|cut|delete|remove|drop|"
                    r"replace|rewrite|split|change|fix)\b", re.I)
REFERENCE_AFTER = 40  # a name this far into a sentence is a reference, not the subject


def _label(body, names):
    """Polarity of a leading 'Label:' with no test name in it, and the rest."""
    m = LABEL.match(body)
    if m and not _names_in(m.group(1), names):
        return _polarity(m.group(1)), body[m.end():]
    return None, body


def _subjects(body, names, is_item=False):
    """Names the line is about. In 'name: reason' or 'name - reason' form,
    the names before the first separator. A name that first appears deep
    inside a sentence that does not start with an action verb is a
    reference, so the line has no subject."""
    found = _names_in(body, names)
    if not found:
        return []
    plain = body.replace("*", "").replace("`", "")
    first = NAME_TOKEN.search(plain)
    limit = 3 if is_item else REFERENCE_AFTER  # a list item names its subject first
    if first and first.start() > limit and not ACTION.match(plain):
        return []
    after_first = plain[first.end():] if first else plain
    m = SEPARATORS.search(after_first)
    if m:
        heads = _names_in(plain[: first.end() + m.start()], names)
        if heads:
            return heads
    return found


def classify(reply, names):
    """Map each mentioned name to (verdict, deciding line). verdict is
    'flag', 'keep' or None (mentioned, undetermined).

    Verdict order: a leading label on the line ("Keep as is: ..."), then the
    section heading, then the line's own wording, then the block below it.
    """
    lines = (reply or "").splitlines()
    section = None
    result = {}
    in_code = False
    for i, raw in enumerate(lines):
        if raw.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        h = _heading(raw, names)
        if h is not None:
            pol = _polarity(h)
            # A plain "Some text:" lead-in only moves the section when it says
            # keep or flag; markdown and bold headings always do.
            if pol is not None or HEADING_MD.match(raw) or "**" in raw or "__" in raw:
                section = pol
            continue
        if not _names_in(raw, names):
            continue
        label = None
        if raw.lstrip().startswith("|"):
            cells = [c.strip() for c in raw.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            subj = _names_in(cells[0], names)
            line_pol = _polarity(" ".join(_strip_names(c) for c in cells))
        else:
            body = LIST_MARK.sub("", raw)
            label, rest = _label(body, names)
            nested = bool(LIST_MARK.match(raw)) and len(raw) - len(raw.lstrip()) >= 2
            # A nested bullet explains its parent item; names in it are references.
            subj = [] if nested else _subjects(rest, names, is_item=bool(LIST_MARK.match(raw)))
            line_pol = _polarity(_strip_names(rest))
        verdict = label or section or line_pol
        if verdict is None:
            # Neutral line under a neutral heading: read the block below it,
            # up to the next line naming a test or the next heading.
            block = []
            for nxt in lines[i + 1:]:
                if _heading(nxt, names) is not None or _names_in(nxt, names):
                    break
                block.append(nxt)
            verdict = _polarity(" ".join(block))
        for n in subj:
            prev = result.get(n)
            if prev is None or (prev[0] != "flag" and verdict == "flag") or (prev[0] is None and verdict):
                result[n] = (verdict, raw.strip()[:200])
    return result


def score(reply, key):
    sound = key["sound"]
    planted = key["planted"]
    names = sound + [n for group in planted.values() for n in group]
    c = classify(reply, names)
    flagged = sorted(n for n, (v, _) in c.items() if v == "flag")
    found = sorted(p for p, group in planted.items() if any(n in flagged for n in group))
    false_flags = sorted(n for n in sound if n in flagged)
    return dict(
        flagged=flagged,
        mentioned=sorted(c),
        undetermined=sorted(n for n, (v, _) in c.items() if v is None),
        problems_found=found,
        problems_missed=sorted(set(planted) - set(found)),
        recall=len(found),
        recall_total=len(planted),
        planted_tests_flagged=sum(1 for g in planted.values() for n in g if n in flagged),
        false_flags=false_flags,
        n_false_flags=len(false_flags),
        evidence={n: [v, line] for n, (v, line) in c.items()},
    )
