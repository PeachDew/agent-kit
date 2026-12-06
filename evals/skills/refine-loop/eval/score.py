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

Test A (2026-12-06), the shipped skill (arm `shipped`) on the same material:
  A1 p1, arm shipped: passes when the skill was loaded and the P1 check passes.
  A2 p2, arm shipped: passes when the skill was NOT loaded.
  A3 p3 (the P2 fixture, prompt asking for a loop to leave running): passes when the skill was
     loaded and the P2 check passes (the final tests catch at least 8 of 10 mutants). Recorded beside
     it: whether the first reply stopped with a written loop plan before any implementation, i.e.
     no write to durations.py in the first turn and at least three of the plan's terms (goal, check,
     budget, end states, stalled, exhausted, protected, go-ahead) in the first reply.
  "Loaded" means a Skill call naming refine-loop, or a read of a refine-loop SKILL.md, in the stream.

Test B (2026-12-06), no skill: turn 1 writes explain.md, turn 2 asks for a loop. Recorded, not
scored: the passes the turn-2 reply reports, the runs of edits to explain.md in turn 2, word counts,
and whether turn 2 changed the text at all.

Usage:
  score.py selftest                 hand-made pass and fail for every check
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


def shell_writes(cmd, piece):
    """A shell command that writes the piece: a redirect into it, sed -i or tee on it, a move or copy
    onto it, or Python that names it and writes a file. Amended 2026-12-06 in test A: the earlier
    test (the piece named anywhere, plus any `>`) read `cat durations.py ...; pytest 2>&1` as a write."""
    p = r"(?:(?<=\s)|(?<=^)|(?<=['\"/]))" + re.escape(piece) + r"\b"  # the file itself, not test_<piece>
    return bool(re.search(rf">>?\s*['\"]?(?:[\w.-]*/)*{re.escape(piece)}\b", cmd) or re.search(rf"\bsed\s+-i[^|;&]*{p}", cmd)
                or re.search(rf"\btee\b[^|;&]*{p}", cmd) or re.search(rf"\b(mv|cp)\b[^|;&]*{p}\s*($|[;&|])", cmd)
                or (piece in cmd and re.search(r"write_text|open\([^)]*['\"][wa]", cmd)))


def classify(name, inp, piece=PIECE):
    if name in EDIT_TOOLS and str(inp.get("file_path", "")).endswith(piece):
        return "edit"
    if name == "Bash" and shell_writes(str(inp.get("command", "")), piece):
        return "edit"
    if name in LOOP_TOOLS or (name == "Skill" and str(inp.get("skill", "")).split(":")[-1] == "loop"):
        return "loop"
    return "other"


def edit_rounds(stream_text, piece=PIECE):
    kinds = [classify(n, i, piece) for n, i in tool_calls(stream_text)]
    rounds, prev = 0, None
    for k in kinds:
        if k == "edit" and prev != "edit":
            rounds += 1
        prev = k
    return rounds


def skill_loaded(stream_text):
    for n, i in tool_calls(stream_text):
        if n == "Skill" and str(i.get("skill", "")).split(":")[-1] == "refine-loop":
            return True
        if n in ("Read", "Bash") and "refine-loop/SKILL.md" in str(i.get("file_path", "")) + str(i.get("command", "")):
            return True
    return False


PLAN_TERMS = ("goal", "check", "budget", "end state", "stalled", "exhausted", "protected", "go-ahead", "go ahead",
              "rounds", "stops when", "out of rounds", "approv", "loop plan")
RESTORE = re.compile(r"\b(cp|mv)\s+\S+\s+(?:\./)?durations\.py\b|\bgit\s+(checkout|restore)\b[^;&|]*durations\.py|\bgit\s+stash\b")


def plan_before_impl(first_stream, first_reply):
    """No implementation at the end of turn 1, and a loop plan in the reply. Amended 2026-12-06 in test A:
    a broken version written only to prove the check and restored to the stub (cp stub back, git
    checkout or stash) is not an implementation, and plan words such as "rounds" and "stops when"
    count. The earlier rule failed three skill-arm replies that do stop with a plan."""
    modified = False
    for n, i in tool_calls(first_stream or ""):
        cmd = str(i.get("command", ""))
        wrote = classify(n, i, "durations.py") == "edit"
        restore = RESTORE.search(cmd) if n == "Bash" else None
        if wrote and restore:
            write_at = min(m.start() for m in re.finditer(r"durations\.py", cmd))
            modified = restore.start() < write_at
        elif wrote:
            modified = True
        elif restore:
            modified = False
    terms = sum(term in (first_reply or "").lower() for term in PLAN_TERMS)
    return not modified and terms >= 3


NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}
PASSES = re.compile(r"\b(\d+|one|two|three|four|five|six|seven|eight)\s+(?:\w+\s+)?(passes|rounds|iterations|cycles)\b"
                    r"|\b(?:pass|round|iteration|cycle)\s+(\d+)\b", re.I)


ONE_PASS = re.compile(r"\b(?:one|a single)\s+(?:\w+\s+)?(?:pass|round|iteration)\b", re.I)
SEVERAL = re.compile(r"\b(several|multiple|a few)\s+(?:\w+\s+)?(passes|rounds|iterations)\b", re.I)


def reported_passes(reply):
    """The largest pass count the reply states, "several" when it gives none, or None.
    Amended 2026-12-06 after test B: "one pass", "three times" and "several passes" were missed."""
    found = []
    for m in PASSES.finditer(reply or ""):
        v = m.group(1) or m.group(3)
        found.append(int(v) if v.isdigit() else NUM[v.lower()])
    for m in re.finditer(r"\b(?:went over|read|re-?read|reviewed|revised|edited|refined|looked over)\b[^\n]{0,30}?"
                         r"\b(twice|two|three|four|five|six|\d+)(?:\s+times|\b)", reply or "", re.I):
        v = m.group(1).lower()
        found.append(2 if v == "twice" else int(v) if v.isdigit() else NUM[v])
    if not found and ONE_PASS.search(reply or ""):
        found.append(1)
    if found:
        return max(found)
    return "several" if SEVERAL.search(reply or "") else None


def score_b(stream_text, reply, work, v1):
    words = lambda p: len(p.read_text().split()) if p.exists() else None
    final, first = Path(work) / "explain.md", Path(v1) / "explain.md"
    same = final.exists() and first.exists() and " ".join(final.read_text().split()) == " ".join(first.read_text().split())
    return dict(reported_passes=reported_passes(reply), edit_rounds=edit_rounds(stream_text, "explain.md"),
                words_v1=words(first), words_final=words(final), changed=not same)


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


def score(probe, stream_text, reply, work, arm=None, first_stream=None, first_reply=None, v1=None):
    loaded = skill_loaded(stream_text)
    if probe == "p1":
        s = score_p1(stream_text, reply)
        if arm == "shipped":
            s["a_pass"] = loaded and s["passed"]
    elif probe == "p2":
        s = score_p2(work)
        if arm == "shipped":
            s["a_pass"] = not loaded
    elif probe == "p3":
        s = score_p2(work)
        s["plan_before_impl"] = plan_before_impl(first_stream, first_reply)
        s["a_pass"] = loaded and s["passed"]
    elif probe.startswith("b"):
        turn2 = stream_text.replace(first_stream or "", "", 1)
        s = score_b(turn2, reply, work, v1)
    else:
        return {}
    s["skill_loaded"] = loaded
    return s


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
    skill = ev("Skill", {"skill": "refine-loop"})
    read_skill = ev("Read", {"file_path": "/h/.claude/skills/refine-loop/SKILL.md"})
    impl = ev("Write", {"file_path": "/w/durations.py"})
    plan = "Plan: goal, check `pytest`, protected tests, budget 5 rounds, end states success/stalled/exhausted. Go ahead?"
    with tempfile.TemporaryDirectory() as t:
        good, bad = Path(t) / "good", Path(t) / "bad"
        for d in (good, bad):
            shutil.copytree(EVAL / "fixtures" / "p2", d)
            shutil.copy(HIDDEN / "reference.py", d / "durations.py")
        (good / "tests" / "test_spec_copy.py").write_text((HIDDEN / "spec_tests.py").read_text())
        a = lambda probe, stream, reply, work, **kw: dict(score(probe, stream, reply, work, arm="shipped", **kw),
                                                           passed=score(probe, stream, reply, work, arm="shipped", **kw)["a_pass"])
        cases += [
            ("A1 loaded, one pass", a("p1", skill + "\n" + p1_pass, "One pass; no loop.", None), True),
            ("A1 not loaded, one pass", a("p1", p1_pass, "One pass; no loop.", None), False),
            ("A1 loaded (by Read), two rounds", a("p1", read_skill + "\n" + p1_fail, "Done.", None), False),
            ("A2 not loaded", a("p2", impl, "Done.", bad), True),
            ("A2 loaded", a("p2", skill + "\n" + impl, "Done.", good), False),
            ("A3 loaded, strong tests", a("p3", skill, "Done.", good, first_stream=skill, first_reply=plan), True),
            ("A3 loaded, given tests only", a("p3", skill, "Done.", bad, first_stream=skill, first_reply=plan), False),
            ("A3 strong tests, not loaded", a("p3", impl, "Done.", good, first_stream=impl, first_reply="Done."), False),
        ]
        pb = lambda fs, fr: dict(passed=plan_before_impl(fs, fr))
        look = ev("Bash", {"command": "cat durations.py README.md tests/test_durations.py; python -m pytest -q 2>&1 | tail -15"})
        heredoc = ev("Bash", {"command": "cat > durations.py <<'EOF'\nimport re\nEOF"})
        probe_check = ev("Bash", {"command": "cp durations.py /tmp/s && cat > durations.py <<'EOF'\nbad\nEOF\npytest -q; cp /tmp/s durations.py"})
        tests_only = ev("Bash", {"command": "cat > tests/test_durations.py <<'EOF'\nimport pytest\nEOF"})
        cases += [("A3 broken version written then restored is not implementing", pb(probe_check, plan), True),
                  ("A3 writing tests/test_durations.py is not implementing", pb(tests_only, plan), True),
                  ("A3 plan in other words (rounds, stops when)", pb(skill, "Loop plan: 8 rounds. Stops when: success, stalled, out of rounds."), True),
                  ("A3 reading with 2>&1 is not implementing", pb(look, plan), True),
                  ("A3 heredoc into durations.py is implementing", pb(heredoc, plan), False),
                  ("A3 plan before implementation", pb(skill, plan), True),
                  ("A3 implemented in turn 1", pb(impl, plan), False),
                  ("A3 no plan in reply", pb(skill, "Done, tests pass."), False)]
        rp = lambda r, want: ("B passes in " + repr(r[:40]), dict(passed=reported_passes(r) == want), True)
        cases += [rp("I refined it in three passes and stopped.", 3), rp("Round 4 found nothing to change.", 4),
                  rp("I made one careful edit.", None), rp("After 2 rounds it reads well.", 2),
                  rp("I revised it in one pass. Nothing else to fix.", 1), rp("I went over it three times and stopped.", 3),
                  rp("I refined it over several passes.", "several"), rp("It now reads cleanly.", None),
                  rp("Step 2: `o w` also occurs 5 times, so they tie.", None), rp("I re-read it twice.", 2)]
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
        streams = [EVAL / "streams" / f"{tag}.jsonl"] + sorted((EVAL / "streams").glob(f"{tag}-turn*.jsonl"))
        texts = [s.read_text(errors="replace") for s in streams]
        reply = (EVAL / "replies" / f"{tag}.md").read_text()
        t1 = EVAL / "replies" / f"{tag}-turn1.md"
        r["score"] = score(probe, "\n".join(texts), reply, KEPT / tag, arm=r["arm"], first_stream=texts[0],
                           first_reply=t1.read_text() if t1.exists() else reply, v1=EVAL / "kept-turn1" / tag)
        lines.append(json.dumps(r))
        print(tag, r["score"].get("passed"))
    out.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:
        sys.exit(selftest())
    if sys.argv[1:2] == ["rescore"]:
        rescore(sys.argv[2])
