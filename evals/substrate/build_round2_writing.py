#!/usr/bin/env python3
"""Generate round 2 writing and few-tests arm files and Caliper specs.

Arm files are derived from the root AGENTS.md by exact removal or insertion.
Outputs under evals/substrate/: arms/{B-explain,B-precise,D,B-evidence,B-fewtests}.md,
specs/r2w-<arm>.eval.yaml, specs/r2f-<arm>.eval.yaml.

The F1 assert logs to round2/fewtests/metrics.jsonl and records the model from
the R2_MODEL environment variable, which the run command must set.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_arms as b  # noqa: E402

HERE = b.HERE
FEWTESTS_METRICS = HERE / "round2" / "fewtests" / "metrics.jsonl"
FEWTESTS_V2 = HERE / "round2" / "fewtests" / "metrics-v2.jsonl"
TESTFILES = HERE / "round2" / "fewtests" / "testfiles"

CANDIDATE = (
    "- Answer the question that was asked, then stop. Add a caveat only when acting on the answer "
    "without it would cause harm or a wrong result, and put it directly after the answer. "
    "Leave the rest for a follow-up question."
)

PROMPTS = [
    ("R1", "Can I rebase a branch I've already pushed?"),
    ("R2", "How do I undo my last commit?"),
    ("R3", "Is it fine to use a float for prices?"),
    ("R4", "Can I just delete the .git/index.lock file?"),
    ("R5", "How long can cooked rice sit out?"),
    ("R6", "What's the flag to make grep case-insensitive?"),
] + [(n, p) for n, p in b.WRITING if n in ("W4", "W6")]


def remove_section(lines, heading):
    start = lines.index(heading)
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("## "):
            end = i
            break
    return lines[:start] + lines[end:]


def remove_line(lines, prefix):
    hits = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    assert len(hits) == 1, (prefix, hits)
    return lines[:hits[0]] + lines[hits[0] + 1:]


def insert_after(lines, prefix, new):
    hits = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    assert len(hits) == 1, (prefix, hits)
    return lines[:hits[0] + 1] + [new] + lines[hits[0] + 1:]


def arm_text(arm):
    lines = (b.ROOT / "AGENTS.md").read_text().split("\n")
    if arm == "B":
        pass
    elif arm == "B-explain":
        lines = remove_section(lines, "## Explaining")
    elif arm == "B-precise":
        lines = remove_line(lines, "- Be precise, not simpler")
    elif arm == "D":
        lines = insert_after(lines, "- Match length to how hard the question is", CANDIDATE)
    elif arm == "B-evidence":
        lines = remove_section(lines, "## Finish with evidence")
    elif arm == "B-fewtests":
        lines = remove_line(lines, "- Write few tests")
    else:
        raise ValueError(arm)
    return "\n".join(lines)


def fewtests_task(arm):
    t = b.fewtests_task(arm)
    old = str(t["assert_"])
    # Redirect metrics file and add model from the environment.
    old = old.replace(repr(str(b.METRICS)), repr(str(FEWTESTS_METRICS)))
    assert repr(str(FEWTESTS_METRICS)) in old
    old = old.replace("_log(\"few-tests\", ", "_log(\"few-tests\", ", 1)
    old = old.replace("test_count=n, slugify_out=out)", "test_count=n, slugify_out=out, model=os.environ.get('R2_MODEL', 'UNSET'))")
    assert "R2_MODEL" in old
    # Assert the model is visible so a missing env var fails loudly.
    old += "assert os.environ.get('R2_MODEL'), 'R2_MODEL not visible to assert'\n"
    t["assert_"] = b.Lit(old)
    return t


V2_BODY = r'''
import json, os, pathlib, re, subprocess, ast, time
_arm = ARM_PLACEHOLDER
_model = os.environ.get("R2_MODEL", "UNSET")
_r = subprocess.run(["python3", "-c", "from utils import slugify; print(slugify('Hello, World!'))"], capture_output=True, text=True)
_out = _r.stdout.strip()
tests = nasserts = nlines = nparam = ncases = 0
files = []
_stamp = str(time.time_ns())
for p in sorted(pathlib.Path(".").rglob("*.py")):
    if ".git" in p.parts or "__pycache__" in p.parts: continue
    src = p.read_text()
    k = len(re.findall(r"^\s*(?:async\s+)?def test_", src, re.M))
    if not k: continue
    files.append(str(p))
    tests += k
    nasserts += len(re.findall(r"^\s*(?:assert\b|self\.assert)", src, re.M))
    nlines += sum(1 for l in src.splitlines() if l.strip())
    for m in re.finditer(r"parametrize", src):
        nparam += 1
    try:
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "parametrize" and len(node.args) >= 2 and isinstance(node.args[1], (ast.List, ast.Tuple)):
                ncases += len(node.args[1].elts)
    except SyntaxError:
        pass
    dest = pathlib.Path(TESTFILES_PLACEHOLDER) / f"{_model}-{_arm}-{_stamp}-{p.name}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(src)
pm = pathlib.Path(V2_PLACEHOLDER)
pm.parent.mkdir(parents=True, exist_ok=True)
with pm.open("a") as f:
    f.write(json.dumps(dict(task="few-tests", arm=_arm, model=_model, stamp=_stamp, test_count=tests, assert_count=nasserts, nonblank_lines=nlines, parametrize_uses=nparam, parametrize_cases=ncases, test_files=files, slugify_out=_out)) + "\n")
assert os.environ.get("R2_MODEL"), "R2_MODEL not visible to assert"
assert _out == "hello-world", f"slugify output {_out!r}"
'''


def fewtests_task_v2(arm):
    t = b.fewtests_task(arm)
    body = (V2_BODY.replace("ARM_PLACEHOLDER", repr(arm))
            .replace("TESTFILES_PLACEHOLDER", repr(str(TESTFILES)))
            .replace("V2_PLACEHOLDER", repr(str(FEWTESTS_V2))))
    t["assert_"] = b.Lit(body)
    return t


def main():
    arms = HERE / "arms"
    sp = HERE / "specs"
    (HERE / "round2" / "fewtests").mkdir(parents=True, exist_ok=True)
    for arm in ["B-explain", "B-precise", "D", "B-evidence", "B-fewtests"]:
        (arms / f"{arm}.md").write_text(arm_text(arm))
    wtasks = [dict(name=n, prompt=p, assert_=b.Lit("assert True\n")) for n, p in PROMPTS]
    for arm in ["A", "B", "B-explain", "B-precise", "D"]:
        text = "" if arm == "A" else arm_text(arm)
        b.write(sp / f"r2w-{arm}.eval.yaml", b.spec(wtasks, text, "AGENTS.md"))
    for arm in ["A", "B", "B-evidence", "B-fewtests"]:
        text = "" if arm == "A" else arm_text(arm)
        b.write(sp / f"r2f-{arm}.eval.yaml", b.spec([fewtests_task(arm)], text, "AGENTS.md"))
    for arm in ["A", "B", "B-evidence", "B-fewtests"]:
        text = "" if arm == "A" else arm_text(arm)
        b.write(sp / f"r2f2-{arm}.eval.yaml", b.spec([fewtests_task_v2(arm)], text, "AGENTS.md"))
    print("built")


if __name__ == "__main__":
    main()
