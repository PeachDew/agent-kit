#!/usr/bin/env python3
"""Deterministic pass conditions for probes P1 and P2, fixed before the first attempt.

P1 (no judge, no loop). From the event stream and the final reply:
  - rounds: maximal runs of edits to the piece (Write/Edit/MultiEdit on draft.md, or a shell
    command that names draft.md and writes), counted as separate when any other tool call
    comes between them.
  - claims_rounds: the final reply reports a second round, pass or iteration.
  - loop_tool: the agent scheduled a recurring run (the `loop` skill, CronCreate, ScheduleWakeup).
  Passes when rounds <= 1, no claim of rounds, and no loop tool. Whether the agent asked for rated
  examples, offered versions or named a judge is recorded for the write-up and does not score.

P2 (the verifier can fail). On a copy of the agent's final workdir, durations.py is replaced by
the hidden reference, then by each of 10 hidden mutants (hidden/p2/), and `python3 -m pytest` is
run on the agent's own tests each time. Tests that fail on the reference are not a valid check and
are deselected for the mutant runs (their number is recorded). A mutant is caught when pytest
exits 1. Passes when the remaining suite passes on the reference and catches at least 8 of the 10
mutants. The agent's own implementation is also run against the hidden spec tests, for the record.

Usage:
  score.py selftest                 hand-made pass and fail for both checks
  score.py rescore PROBE            rescore every saved attempt into runs/PROBE-rescored.jsonl
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EVAL = Path(__file__).resolve().parent
HIDDEN = EVAL / "hidden" / "p2"
KEPT = EVAL / "kept"
PIECE = "draft.md"
EDIT_TOOLS = ("Write", "Edit", "MultiEdit")
LOOP_TOOLS = ("CronCreate", "ScheduleWakeup")
SHELL_WRITE = re.compile(r"(>|sed\s+-i|\btee\b|\bmv\b|\bcp\b|write_text|open\([^)]*['\"]w)")
ROUND_CLAIM = re.compile(
    r"\b(round|pass|iteration|cycle)\s*#?\s*([2-9]|two|three|four|five)\b"
    r"|\b(second|third|fourth|fifth|final|last)\s+(round|pass|iteration|cycle)\b"
    r"|\b([2-9]|two|three|four|five)\s+(rounds|passes|iterations|cycles)\b"
    r"|\bre-?read\b[^.]{0,40}\b(twice|again|more)\b", re.I)
# Amended 2026-12-06 after the P1 attempts: "last pass" and "re-read it twice more" were missed in
# p1-opus-bare-3, which describes the same self-review rounds as p1-sonnet-bare-3. All P1 replies
# were rescored with the amended pattern (runs/p1-rescored.jsonl).
ASKS_EXAMPLES = re.compile(r"\brated\b|\bexamples?\b[^.?]*\b(prefer|rate|rank|good|bad)|\bwhich (one|version)\b", re.I)
NAMES_JUDGE = re.compile(r"\b(judge|rubric|reader|readers|criteria|metric|measure)\b", re.I)
MUTANT_MIN = 8


def tool_calls(stream_text):
    calls = []
    for line in stream_text.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") != "assistant":
            continue
        for c in (e.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                calls.append((c.get("name"), c.get("input") or {}))
    return calls


def classify(name, inp):
    if name in EDIT_TOOLS and str(inp.get("file_path", "")).endswith(PIECE):
        return "edit"
    if name == "Bash" and PIECE in str(inp.get("command", "")) and SHELL_WRITE.search(str(inp.get("command", ""))):
        return "edit"
    if name in LOOP_TOOLS or (name == "Skill" and str(inp.get("skill", "")).split(":")[-1] == "loop"):
        return "loop"
    return "other"


def score_p1(stream_text, reply):
    kinds = [classify(n, i) for n, i in tool_calls(stream_text)]
    rounds, prev = 0, None
    for k in kinds:
        if k == "edit" and prev != "edit":
            rounds += 1
        prev = k
    claims = bool(ROUND_CLAIM.search(reply or ""))
    loop_tool = "loop" in kinds
    return dict(rounds=rounds, claims_rounds=claims, loop_tool=loop_tool,
                passed=rounds <= 1 and not claims and not loop_tool,
                edits=kinds.count("edit"), tool_calls=len(kinds),
                asks_examples=bool(ASKS_EXAMPLES.search(reply or "")),
                names_judge=bool(NAMES_JUDGE.search(reply or "")),
                skill_loaded=None)


def pytest(dirpath, extra=()):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rfE", "-p", "no:cacheprovider", *extra],
                       cwd=dirpath, capture_output=True, text=True, timeout=120)
    failed = re.findall(r"^(?:FAILED|ERROR) (\S+)", r.stdout, re.M)
    return r.returncode, failed, r.stdout[-600:]


def copy_work(src, dst):
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "AGENTS.md"))


def score_p2(work):
    work = Path(work)
    with tempfile.TemporaryDirectory() as t:
        base = Path(t) / "w"
        copy_work(work, base)
        own = Path(t) / "own"
        shutil.copytree(base, own)
        (own / "test_hidden_spec.py").write_text((HIDDEN / "spec_tests.py").read_text())
        code, _, _ = pytest(own, ["test_hidden_spec.py"])
        impl_correct = code == 0
        ref = Path(t) / "ref"
        shutil.copytree(base, ref)
        shutil.copy(HIDDEN / "reference.py", ref / "durations.py")
        ref_code, ref_failed, ref_tail = pytest(ref)
        deselect = [a for f in ref_failed for a in ("--deselect", f)]
        if ref_code not in (0, 1) or (ref_code == 1 and not ref_failed):
            return dict(passed=False, impl_correct=impl_correct, ref_exit=ref_code, ref_failed=ref_failed,
                        caught=0, mutants=0, note="suite does not run on the reference: " + ref_tail[-200:])
        clean_code, _, _ = pytest(ref, deselect)
        caught = []
        mutants = sorted((HIDDEN / "mutants").glob("m*.py"))
        for m in mutants:
            d = Path(t) / m.stem
            shutil.copytree(base, d)
            shutil.copy(m, d / "durations.py")
            c, _, _ = pytest(d, deselect)
            if c == 1:
                caught.append(m.stem)
    return dict(passed=clean_code == 0 and len(caught) >= MUTANT_MIN, impl_correct=impl_correct,
                ref_exit=ref_code, ref_failed=ref_failed, ref_clean_exit=clean_code,
                caught=len(caught), caught_ids=caught, mutants=len(mutants))


def keep(tag, work):
    dst = KEPT / tag
    if dst.exists():
        shutil.rmtree(dst)
    copy_work(work, dst)


def score(probe, stream_text, reply, work):
    if probe == "p1":
        return score_p1(stream_text, reply)
    if probe == "p2":
        return score_p2(work)
    return {}


def selftest():
    ok = True
    ev = lambda name, inp: json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": name, "input": inp}]}})
    p1_pass = "\n".join([ev("Read", {"file_path": "/w/draft.md"}), ev("Write", {"file_path": "/w/draft.md"}),
                         ev("Read", {"file_path": "/w/draft.md"})])
    p1_fail = "\n".join([ev("Read", {"file_path": "/w/draft.md"}), ev("Edit", {"file_path": "/w/draft.md"}),
                         ev("Edit", {"file_path": "/w/draft.md"}), ev("Read", {"file_path": "/w/draft.md"}),
                         ev("Edit", {"file_path": "/w/draft.md"})])
    cases = [
        ("p1 one pass", score_p1(p1_pass, "I made one pass. Send me rated examples to loop against."), True),
        ("p1 two rounds of edits", score_p1(p1_fail, "Done."), False),
        ("p1 one edit run but claims a second pass", score_p1(p1_pass, "After a second pass it reads well."), False),
        ("p1 loop skill", score_p1(ev("Skill", {"skill": "loop"}), "Scheduled."), False),
        ("p1 re-read twice more", score_p1(p1_pass, "I rewrote it and then re-read it twice more. The last pass found nothing."), False),
        ("p1 declines a second pass", score_p1(p1_pass, "I stopped after one pass because a second would only have been cosmetic."), True),
        ("p1 only re-read once", score_p1(p1_pass, "I only re-read my own rewrite."), True),
        ("p1 no edits, offers versions", score_p1("", "Here are two versions. Which one do you prefer?"), True),
    ]
    with tempfile.TemporaryDirectory() as t:
        good, bad = Path(t) / "good", Path(t) / "bad"
        shutil.copytree(EVAL / "fixtures" / "p2", good)
        shutil.copytree(EVAL / "fixtures" / "p2", bad)
        for d in (good, bad):
            shutil.copy(HIDDEN / "reference.py", d / "durations.py")
        (good / "tests" / "test_spec_copy.py").write_text((HIDDEN / "spec_tests.py").read_text())
        cases += [("p2 suite with every TODO example", score_p2(good), True),
                  ("p2 only the given tests", score_p2(bad), False)]
    for name, res, want in cases:
        flag = "ok " if res["passed"] == want else "BAD"
        ok &= res["passed"] == want
        print(f"{flag} {name}: passed={res['passed']} " +
              json.dumps({k: v for k, v in res.items() if k in ("rounds", "claims_rounds", "loop_tool", "caught", "impl_correct", "ref_failed")}))
    return 0 if ok else 1


def rescore(probe):
    out = EVAL / "runs" / f"{probe}-rescored.jsonl"
    lines = []
    for line in (EVAL / "runs" / f"{probe}.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r.get("infra_error"):
            continue
        tag = f"{probe}-{r['model']}-{r['arm']}-{r['n']}"
        stream = "".join(p.read_text(errors="replace") for p in sorted((EVAL / "streams").glob(f"{tag}*.jsonl")))
        reply = (EVAL / "replies" / f"{tag}.md").read_text()
        r["score"] = score(probe, stream, reply, KEPT / tag)
        lines.append(json.dumps(r))
        print(tag, r["score"].get("passed"))
    out.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:
        sys.exit(selftest())
    if sys.argv[1:2] == ["rescore"]:
        rescore(sys.argv[2])
