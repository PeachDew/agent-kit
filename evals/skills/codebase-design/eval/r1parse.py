"""Score an R1 review reply: which planted problems and which decoys it lists as problems.

The reply is cut into blocks (headings, list items, table rows, paragraphs).
A block's subjects are the package names in its lead: a heading's text, the
start of a list item or paragraph up to the first separator, or a table row's
leading cells. A block counts as "fine" when it sits under a heading or label
that says the items are fine, or when its own lead says so. Names that are the
subject of a non-fine block are flagged. Names mentioned only in a block's body
(for example "called from run_example") are not subjects.

score(reply) -> dict with per-item hits, recall, decoys flagged, problems listed.
"""
import ast
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE / "tasks" / "R1" / "minitrain"
KEY = json.loads((HERE / "fixtures" / "r1_key.json").read_text())


def _package_names():
    """name -> canonical name for every def/class in the package.

    Methods map to their class unless the method itself is a scored name.
    Returns (top_level, methods) where methods maps method -> class.
    """
    top, methods = {}, {}
    for path in sorted(PKG.glob("*.py")):
        tree = ast.parse(path.read_text())
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                top[node.name] = node.name
            if isinstance(node, ast.ClassDef):
                for sub in node.body:
                    if isinstance(sub, ast.FunctionDef):
                        methods.setdefault(sub.name, node.name)
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name) and t.id.isupper():
                        top[t.id] = t.id
    return top, methods


TOP, METHODS = _package_names()
SCORED = {}
for item in KEY["planted"] + KEY["decoys"]:
    for n in item["names"]:
        SCORED[n] = item["id"]
# Scored methods (predict_row) are names in their own right.
for n in SCORED:
    if n in METHODS and n not in TOP:
        TOP[n] = n


def _distinctive(tok):
    return "_" in tok.strip("_") or re.search(r"[a-z][A-Z]", tok) or (tok.isupper() and len(tok) > 3)


IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*")


def _resolve(dotted, in_code):
    """Canonical package name for a (possibly dotted) identifier, or None."""
    parts = dotted.split(".")
    for i in range(len(parts) - 1, -1, -1):
        p = parts[i]
        if p.startswith("__") and p.endswith("__"):
            continue
        if p in TOP:
            if in_code or _distinctive(p):
                return TOP[p]
            continue
        if p in METHODS and i > 0 and parts[i - 1] in TOP:
            return METHODS[p]
    return None


def mentions(text):
    """(start, end, canonical) for each package name mentioned in text, in order."""
    out = []
    spans = []
    for m in re.finditer(r"`([^`]+)`", text):
        spans.append(m.span())
        for t in IDENT.finditer(m.group(1)):
            r = _resolve(t.group(0), True)
            if r:
                out.append((m.start(), m.end(), r))
    plain = list(text)
    for a, b in spans:
        plain[a:b] = " " * (b - a)
    for t in IDENT.finditer("".join(plain)):
        r = _resolve(t.group(0), False)
        if r:
            out.append((t.start(), t.end(), r))
    return sorted(out)


def names_in(text):
    """Canonical package names mentioned in text, in order of first mention."""
    found = []
    for _, _, r in mentions(text):
        if r not in found:
            found.append(r)
    return found


CONNECTOR = re.compile(r"^[\s`*_,/&+()]*(?:\b(?:and|or|plus|vs\.?|versus|with)\b)?[\s`*_,/&+()]*$", re.I)


def subjects_of(lead):
    """Names in the leading cluster of a lead: the first name and any joined to it.

    "`fit_model` is a pass-through to `train_epochs`" -> [fit_model];
    "`FeatureStats` / `FeatureTransform`" -> both.
    """
    ms = mentions(lead)
    if not ms:
        return []
    out = [ms[0][2]]
    prev_end = ms[0][1]
    for a, b, r in ms[1:]:
        between = re.sub(r"\([^()]*\.py[^()]*\)|\b\w+\.py\b|\(\)", " ", lead[prev_end:a])
        if a < prev_end or CONNECTOR.match(between):
            if r not in out:
                out.append(r)
            prev_end = max(prev_end, b)
        else:
            break
    return out


FINE_SECTION = re.compile(
    r"\b(fine|sound|ok|okay|acceptable|justified|legitimate|reasonable|well[- ]designed|"
    r"no (design )?(problems?|issues?|changes?)|not (a )?(problems?|issues?|red flags?)|non-?issues?|"
    r"left alone|leave (alone|as[- ]is)|deliberately|on purpose|looks? (suspicious|similar|like)|"
    r"false positives?|not flagged|don'?t (need|flag)|holds? up|earns? (its|their) keep|what works|"
    r"strengths?|good (as[- ]is|design|choices?)|checked and|without (a )?problems?|"
    r"intentionally|correctly|no action|nothing to (fix|change)|kept)\b",
    re.I,
)
PROBLEM_SECTION = re.compile(
    r"\b(problems?|issues?|smells?|red flags?|concerns?|findings?|flaws?|defects?|bugs?|"
    r"severity|high|medium|low|minor|major|priority)\b",
    re.I,
)
FINE_LEAD = re.compile(
    r"\b(is|are|was|were|looks?|looked|seems?|seemed|reads?)\s+(also\s+|actually\s+|perfectly\s+|entirely\s+)?"
    r"(fine|ok|okay|sound|acceptable|reasonable|justified|legitimate|good|correct|appropriate)\b"
    r"|\bnot (a |an )?(problem|issue|red flag|smell|pass-through)\b"
    r"|\b(have|has|with) no (real |actual |design |significant |major )?(problem|issue)s?\b"
    r"|\bno (real |actual |design )?(problem|issue|change)s?\b"
    r"|\((fine|ok|sound|no problem|not a problem)\)"
    r"|^\W*(fine|ok|okay|sound|acceptable|no problem|not a problem)\b"
    r"|[:—–-]\s*(fine|ok|okay|sound|acceptable|no problem|not a problem)\b"
    r"|✓|✅|\bleave (it|them)?\s*(alone|as[- ]is)\b|\bkeep (it|them|as[- ]is)\b",
    re.I,
)
# A fine-sounding phrase that does not clear the item ("a pair would be fine, but").
NOT_FINE = re.compile(r"\b(would|could|might) (be|look|seem)\s+(fine|ok|okay|sound|acceptable)|\bbut\b|\bhowever\b|\bexcept\b|\bnot (fine|ok|okay|sound|acceptable)\b", re.I)
CELL_FINE = re.compile(r"^\W*(fine|ok|okay|sound|no|none|no problem|not a problem|keep|acceptable|justified|✓|✅)\W*$", re.I)
CELL_PROBLEM = re.compile(r"^\W*(yes|problem|flag(ged)?|✗|❌)\W*$", re.I)

LIST_RX = re.compile(r"^(\s*)(?:[-*+•]|\d+[.)])\s+(.*)$")
HEAD_RX = re.compile(r"^(#{1,6})\s+(.*)$")
SEP_RX = re.compile(r"^\s*\|?\s*:?-{2,}")
BOLD_LINE = re.compile(r"^\s*(\*\*|__)(.+?)(\*\*|__)\s*:?\s*$")


def _lead(text):
    """The start of an item: up to the first separator after its first words."""
    t = text.strip()
    t = re.sub(r"^\*\*(.+?)\*\*", r"\1", t)
    cut = re.search(r"(?<!`):\s|\s[—–]\s|\s-\s|[—–]|\.\s|;\s|\n", t)
    head = t[: cut.start()] if cut else t
    return head[:160]


def _first_sentence(text):
    t = text.strip()
    m = re.search(r"(?<=[.!?])\s|\n", t)
    return t[: m.start()] if m else t


def _blocks(reply):
    """Yield dicts: kind, lead, text, section (fine/problem/None)."""
    lines = (reply or "").splitlines()
    stack = []  # (level, state)
    label = None  # pseudo-section from a label line, cleared by headings
    blocks = []
    cur = None
    in_code = False
    table_header = None

    def section():
        if label is not None:
            return None if label == "neutral" else label
        for _, st in reversed(stack):
            if st is not None:
                return st
        return None

    def classify(text):
        if FINE_SECTION.search(text) and not re.search(r"\bnot (fine|ok|sound)\b", text, re.I):
            return "fine"
        if PROBLEM_SECTION.search(text):
            return "problem"
        return None

    for raw in lines:
        if raw.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            if cur is not None:
                cur["text"] += "\n" + raw
            continue
        h = HEAD_RX.match(raw)
        if h:
            level = len(h.group(1))
            text = h.group(2).strip()
            while stack and stack[-1][0] >= level:
                stack.pop()
            subjects = names_in(text)
            st = classify(text) if not subjects else None
            if subjects:
                lead_fine = bool(FINE_LEAD.search(text)) and not NOT_FINE.search(text)
                stack.append((level, None))
                cur = dict(kind="heading", lead=text, text=text, section=section(), lead_fine=lead_fine, indent=-1, title=True)
                blocks.append(cur)
            else:
                stack.append((level, st))
                cur = None
            label = None
            table_header = None
            continue
        if raw.strip().startswith("|"):
            if SEP_RX.match(raw.strip().strip("|")):
                continue
            cells = [c.strip() for c in raw.strip().strip("|").split("|")]
            if table_header is None and not any(names_in(c) for c in cells):
                table_header = cells
                st = classify(" ".join(cells))
                continue
            lead_cells = []
            for c in cells:
                lead_cells.append(c)
                if names_in(c):
                    break
            fine = any(CELL_FINE.match(c) for c in cells[1:]) and not any(CELL_PROBLEM.match(c) for c in cells[1:])
            if not fine:
                for c in cells[len(lead_cells):]:
                    if FINE_LEAD.search(_first_sentence(c)) and not NOT_FINE.search(_first_sentence(c)):
                        fine = True
                        break
            cur = dict(kind="row", lead=" ".join(lead_cells), text=" | ".join(cells), section=section(), lead_fine=fine, indent=0)
            blocks.append(cur)
            continue
        table_header = None
        if not raw.strip():
            continue
        m = LIST_RX.match(raw)
        if m:
            indent = len(m.group(1).replace("\t", "    "))
            body = m.group(2)
            if cur is not None and cur["kind"] in ("item", "para") and indent > cur.get("indent", 0) and names_in(_lead(cur["text"])):
                cur["text"] += "\n" + body
                continue
            # Bullets under a heading or bold title that names a function belong to it,
            # unless the bullet opens with its own bold title.
            if cur is not None and cur.get("title") and not body.lstrip().startswith(("**", "__")):
                cur["text"] += "\n" + body
                continue
            lead = _lead(body)
            lead_fine = bool(FINE_LEAD.search(lead) or FINE_LEAD.search(_first_sentence(body))) and not NOT_FINE.search(_first_sentence(body))
            if not names_in(lead) and re.match(r"^\s*(\*\*|__)?[^`]{0,80}:\s*(\*\*|__)?\s*$", body):
                label = classify(body) or "neutral"
            cur = dict(kind="item", lead=lead, text=body, section=section(), lead_fine=lead_fine, indent=indent)
            blocks.append(cur)
            continue
        b = BOLD_LINE.match(raw)
        stripped = raw.strip()
        if (b and not names_in(b.group(2))) or (stripped.endswith(":") and len(stripped) < 90 and not names_in(stripped)):
            label = classify(stripped) or "neutral"
            cur = None
            continue
        if raw.startswith((" ", "\t")) and cur is not None:
            cur["text"] += "\n" + stripped
            continue
        lead = _lead(stripped)
        ms = mentions(lead)
        if stripped.startswith(("**", "`")) or (ms and ms[0][0] <= 2):
            lead_fine = bool(FINE_LEAD.search(lead) or FINE_LEAD.search(_first_sentence(stripped))) and not NOT_FINE.search(_first_sentence(stripped))
            cur = dict(kind="para", lead=lead, text=stripped, section=section(), lead_fine=lead_fine, indent=0,
                       title=bool(b) and bool(names_in(b.group(2))))
            blocks.append(cur)
        elif cur is not None:
            cur["text"] += "\n" + stripped
    return blocks


def score(reply):
    blocks = _blocks(reply)
    flagged, fine = [], []
    problem_blocks = 0
    for b in blocks:
        subjects = subjects_of(b["lead"])
        if not subjects:
            continue
        is_fine = b["section"] == "fine" or b["lead_fine"]
        b["subjects"] = subjects
        b["fine"] = is_fine
        target = fine if is_fine else flagged
        for s in subjects:
            if s not in target:
                target.append(s)
        if not is_fine:
            problem_blocks += 1
    hits = {}
    for item in KEY["planted"]:
        hits[item["id"]] = any(n in flagged for n in item["names"])
    decoys = {}
    for item in KEY["decoys"]:
        decoys[item["id"]] = any(n in flagged for n in item["names"])
    groups = set()
    for n in flagged:
        groups.add(SCORED.get(n, n))
    return dict(
        hits=hits,
        recall=sum(hits.values()),
        decoys=decoys,
        decoys_flagged=sum(decoys.values()),
        problems_listed=len(groups),
        problem_blocks=problem_blocks,
        flagged=flagged,
        fine=[n for n in fine if n not in flagged],
        other_flagged=[n for n in flagged if n not in SCORED],
    )


if __name__ == "__main__":
    import sys

    text = open(sys.argv[1]).read() if len(sys.argv) > 1 else sys.stdin.read()
    print(json.dumps(score(text), indent=1))
