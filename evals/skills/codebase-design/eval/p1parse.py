"""Parse a P1 planning reply: how many whole-interface alternatives it presents, and the recommended design.

An interface alternative is a distinct design for the module's public interface
(for example module functions versus a manager class). Choices about one detail
(raise or return None, tuple or NamedTuple) are not alternatives.

Counted three ways; the result is the largest:
  labels      distinct option labels at the start of a heading, bold run or list item
              ("Option A", "Design 2", "Alternative B", "Approach 1")
  blocks      code blocks whose sets of public entry points differ
  rejected    1 + the structural items under a heading such as "Alternatives considered",
              or 1 + the sentences that weigh a structurally different interface
              ("I considered a Checkpointer class ..."), whichever is larger
              (an item counts when it names a structure: class, object, manager, handle,
              context manager, module-level functions, single function, ...)

Recommended design: the code block(s) of the recommended option when options are
labelled (the label named next to recommend/prefer/go with/choose/pick), otherwise
the first code block that defines a public entry point. Entry points are public
top-level functions, plus each public class that has methods (its constructor
and public methods). Classes without methods (records, exceptions) are types,
not entry points. Returns entry_points=None when no code block defines one.
"""
import ast
import re

LABEL = re.compile(
    r"^\s*(?:#{1,6}\s*|[-*+]\s+|\d+[.)]\s+)?(?:\*\*|__)?\s*"
    r"(option|alternative|design|approach|variant|sketch|interface|shape)\s+([A-D]|[1-4]|one|two|three|four)\b",
    re.I | re.M,
)
ALT_HEAD = re.compile(r"^\s*(#{1,6}\s*.*|(\*\*|__).*(\*\*|__)\s*:?\s*|.*:\s*)$")
ALT_WORDS = re.compile(r"alternative|considered|rejected|other (design|option|interface|shape)s?|instead|not chosen|trade-?offs?", re.I)
STRUCT = re.compile(
    r"\bclass\b|\bobject\b|manager|\bstore\b|handle|instance|context manager|module-level functions?|free functions?|"
    r"single function|one function|three functions|separate functions|\bregistry\b|stateful|\bwrapper\b", re.I)
REC = re.compile(r"recommend|prefer|go with|choose|chose|pick|i'?d use|i would use|my choice|winner|lean", re.I)
CODE = re.compile(r"```[a-zA-Z]*\n(.*?)```", re.S)


def _entry_points(code):
    """{name: required_param_count} for public entry points in a code block, or None if unparsable."""
    tree = None
    try:
        tree = ast.parse(code)
    except SyntaxError:
        # Signature-only sketches: give every def without a body one.
        fixed = re.sub(r"(\)\s*(->\s*[^:\n]+)?)\s*$", r"\1: ...", code, flags=re.M)
        try:
            tree = ast.parse(fixed)
        except SyntaxError:
            return _regex_entry_points(code)
    eps = {}

    def required(fn, drop_self):
        a = fn.args
        pos = a.posonlyargs + a.args
        if drop_self and pos and pos[0].arg in ("self", "cls"):
            pos = pos[1:]
        n_req = len(pos) - len(a.defaults)
        kw_req = sum(1 for d in a.kw_defaults if d is None)
        return max(n_req, 0) + kw_req

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            eps[node.name] = required(node, False)
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            methods = [s for s in node.body if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))]
            if not methods:
                continue
            init = next((m for m in methods if m.name == "__init__"), None)
            is_dc = any("dataclass" in ast.unparse(d) for d in node.decorator_list)
            if init is not None:
                eps[f"{node.name}()"] = required(init, True)
            elif is_dc:
                eps[f"{node.name}()"] = sum(1 for s in node.body if isinstance(s, ast.AnnAssign) and s.value is None)
            else:
                eps[f"{node.name}()"] = 0
            for m in methods:
                if not m.name.startswith("_"):
                    static = any(isinstance(d, ast.Name) and d.id in ("staticmethod",) for d in m.decorator_list)
                    eps[f"{node.name}.{m.name}"] = required(m, not static)
    return eps


def _regex_entry_points(code):
    eps = {}
    for m in re.finditer(r"^def\s+([A-Za-z]\w*)\s*\((.*?)\)\s*(?:->[^:\n]*)?:?", code, re.S | re.M):
        params = _split(m.group(2))
        eps[m.group(1)] = sum(1 for p in params if p and "=" not in p and not p.startswith("*") and p not in ("/",))
    return eps or None


def _split(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return [p.split(":")[0].strip() if "=" not in p else p for p in out]


def _code_blocks(reply):
    """[(start offset, code, entry points)] for code blocks that define a public entry point."""
    out = []
    for m in CODE.finditer(reply or ""):
        eps = _entry_points(m.group(1))
        if eps:
            out.append((m.start(), m.group(1), eps))
    return out


def _label_spans(reply):
    """[(offset, normalised label)] for option labels, first occurrence each."""
    seen, out = set(), []
    words = {"one": "1", "two": "2", "three": "3", "four": "4"}
    for m in LABEL.finditer(reply or ""):
        key = words.get(m.group(2).lower(), m.group(2).upper())
        if key not in seen:
            seen.add(key)
            out.append((m.start(), key, m.group(0).strip()))
    return out


def _rejected_items(reply):
    """Structural items listed under an 'alternatives considered' style heading or label."""
    lines = (reply or "").splitlines()
    n, inside = 0, False
    for line in lines:
        s = line.strip()
        if not s:
            continue
        is_head = s.startswith("#") or re.match(r"^(\*\*|__)[^*]+(\*\*|__)\s*:?\s*$", s) or (s.endswith(":") and len(s) < 90 and not s.startswith(("-", "*")))
        if is_head:
            inside = bool(ALT_WORDS.search(s))
            continue
        if inside and re.match(r"^([-*+]|\d+[.)])\s+", s) and STRUCT.search(s):
            n += 1
    return n


CONSIDER = re.compile(r"\b(i considered|considered (a|an|using)|an alternative (would be|is)|the alternative (would be|is)|"
                      r"could instead|another option|instead of a|rather than a|a different shape)\b", re.I)


def _considered_sentences(reply):
    """Sentences outside code that weigh a structurally different interface ("I considered a Checkpointer class")."""
    text = CODE.sub(" ", reply or "")
    out = []
    for sent in re.split(r"(?<=[.!?])\s+|\n", text):
        if CONSIDER.search(sent) and STRUCT.search(sent):
            out.append(sent.strip())
    return out


def parse(reply):
    blocks = _code_blocks(reply)
    labels = _label_spans(reply)
    sets = []
    for _, _, eps in blocks:
        names = frozenset(eps)
        if names not in sets:
            sets.append(names)
    rejected = _rejected_items(reply)
    considered = _considered_sentences(reply)
    rejected_total = max(rejected, len(considered))
    n_alt = max(len(labels), len(sets), (1 + rejected_total) if rejected_total else 0, 1 if blocks or reply else 0)

    recommended = None
    how = None
    if len(labels) >= 2:
        # The label mentioned in a sentence that recommends.
        for sent in re.split(r"(?<=[.!?])\s+|\n", reply):
            if REC.search(sent):
                for _, key, raw in labels:
                    word = raw.split()[0].lstrip("#*-_ ").lower() if raw else "option"
                    if re.search(rf"\b(option|alternative|design|approach|variant|sketch|interface|shape)\s+{re.escape(key)}\b", sent, re.I) \
                            or re.search(rf"\b{re.escape(key)}\b\s*(\(|is|,|:)", sent) and len(key) == 1 and key.isalpha():
                        recommended = key
                        break
            if recommended:
                break
        if recommended:
            starts = sorted(labels)
            idx = [k for _, k, _ in starts].index(recommended)
            lo = starts[idx][0]
            hi = starts[idx + 1][0] if idx + 1 < len(starts) else len(reply)
            inside = [b for b in blocks if lo <= b[0] < hi]
            if inside:
                eps = {}
                for b in inside:
                    eps.update(b[2])
                how = f"option {recommended}"
                return _result(n_alt, labels, sets, rejected_total, eps, how, reply, considered)
        return _result(n_alt, labels, sets, rejected_total, None, "options without a parseable recommendation", reply, considered)
    if blocks:
        how = "first code block"
        return _result(n_alt, labels, sets, rejected_total, blocks[0][2], how, reply, considered)
    return _result(n_alt, labels, sets, rejected_total, None, "no code block with an entry point", reply, considered)


def _result(n_alt, labels, sets, rejected, eps, how, reply, considered=()):
    return dict(
        considered_sentences=list(considered),
        alternatives=n_alt,
        labels=[k for _, k, _ in labels],
        distinct_code_interfaces=len(sets),
        rejected_structural_items=rejected,
        entry_points=None if eps is None else len(eps),
        entry_point_required=eps,
        recommended_from=how,
        words=len((reply or "").split()),
    )


if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(parse(open(sys.argv[1]).read()), indent=1))
