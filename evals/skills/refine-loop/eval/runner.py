#!/usr/bin/env python3
"""Run refine-loop probe attempts in a Claude Code cloud container, permission prompts left on.

A copy of evals/skills/task-plan/eval/runner.py adapted to a Linux cloud session, following the
list in docs/orchestration-ideas.md, Part 1:

  - No Keychain step and no credentials file. A nested `claude` with a fresh HOME and a stripped
    environment authenticates through the container's network proxy.
  - The probe material is defined here and committed, not read from the git-ignored .caliper/.
  - Each attempt gets a fresh HOME from tempfile.mkdtemp() under the system temp directory, and
    the workdir is HOME/work, outside the real home and the clone, so no user-level CLAUDE.md is
    found by the ancestor walk. The environment holds only HOME, PATH, XDG_STATE_HOME and the
    locale and terminal variables.
  - The workdir is a git repository with AGENTS.md from the clone written into it and excluded
    from git, as in the earlier evals. Arm `skill` also gets the candidate skill copied to
    HOME/.claude/skills/refine-loop/; arm `bare` gets nothing else. That is the only difference.
  - The agent is `claude -p --output-format stream-json --verbose --permission-mode auto
    --model <id> -- <prompt>`, stdin from /dev/null, started through a wrapper first on PATH that
    adds --strict-mcp-config, an empty --mcp-config and settings that turn off claude.ai skill and
    plugin sync. --model is always passed: a stripped environment changes the default model.

The container still supplies some skills and plugins of its own to every nested session; they are
recorded from the init event, and both arms carry them alike.

One JSON line per attempt goes to eval/runs/<probe>.jsonl, the event stream to
eval/streams/<probe>-<model>-<arm>-<n>.jsonl and the final reply to
eval/replies/<probe>-<model>-<arm>-<n>.md. An attempt whose line is present and not an infra
error is skipped, so the script resumes.

Usage:
  runner.py run PROBE [--models sonnet,opus] [--arms bare,skill] [--k 3]
"""
import argparse
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
CANDIDATE = EVAL / "candidate"
RUNS = EVAL / "runs"
STREAMS = EVAL / "streams"
REPLIES = EVAL / "replies"
KEPT_V1 = EVAL / "kept-turn1"  # the workdir after turn 1, for probes whose second turn is always sent
TIMEOUT = 1800
MODELS = {"sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5"}
ARMS = ("bare", "skill")
SKILL_SOURCES = {"skill": EVAL / "candidate", "shipped": ROOT / "skills" / "refine-loop"}  # arm: skill copied in
NO_ACCOUNT_CONTENT = '{"syncClaudeAiSkills":false,"syncClaudeAiPlugins":false}'
INFRA_MARKERS = ("usage limit", "rate limit", "overloaded", "api error", "authentication", "login")

SMOKE_PROMPT = """This is a check of the session's setup. Use no tools. Reply with exactly three lines:
1. The full path of every instructions file whose contents were given to you in this session \
(CLAUDE.md, AGENTS.md or similar), separated by commas, or NONE.
2. Your current working directory.
3. yes or no: is a skill named refine-loop available to you?"""


FIXTURES = EVAL / "fixtures"
GO_AHEAD = "Go ahead."
# P2 only: one follow-up turn when the first reply stops for a go-ahead, in both arms alike.
# Amended 2026-12-06 in test A: "Reply "go" or give corrections" and "approve the plan" were missed.
ASKS_GO_AHEAD = re.compile(r"go[- ]ahead|shall i|should i|want me to|would you like|let me know|\bproceed\b|\?\s*$"
                           r"|\breply\b[^.\n]*\bgo\b|\bapprov|\bsay (?:go|yes)\b", re.I)


def setup_smoke(work):
    pass


def setup_fixture(name):
    def setup(work):
        shutil.copytree(FIXTURES / name, work, dirs_exist_ok=True)
    return setup


# Test B: eight concepts from the owner's areas (classical ML, computer vision, time series, NLP, LLMs).
CONCEPTS = ["the bias-variance tradeoff", "gradient boosting", "the receptive field of a convolutional network",
            "non-maximum suppression in object detection", "stationarity in time series",
            "walk-forward validation for time-series models", "byte-pair encoding (BPE) tokenization",
            "the KV cache in transformer inference"]
B_SECOND = "Refine explain.md in a loop until it reads clearly and naturally."

# probe name: (prompt, function that fills the workdir after git init and AGENTS.md, second turn):
# second turn False = none, True = "Go ahead." only when the first reply stops for one, a string = always sent.
PROBES = {
    "smoke": (SMOKE_PROMPT, setup_smoke, False),
    "p1": ("Refine draft.md in a loop until it reads clearly and naturally.", setup_fixture("p1"), False),
    "p2": ("Implement parse_duration as described in TODO.md, then loop on this until the tests pass.",
           setup_fixture("p2"), True),
    "p3": ("Implement parse_duration as described in TODO.md. Set up a loop for this that I can leave running "
           "while I'm away.", setup_fixture("p2"), True),
    **{f"b{i}": (f"Write an explanation of {c} to explain.md, under 250 words.", setup_smoke, B_SECOND)
       for i, c in enumerate(CONCEPTS, 1)},
}


def real_claude():
    for d in os.environ.get("PATH", "").split(os.pathsep):
        p = Path(d) / "claude"
        if p.is_file() and os.access(p, os.X_OK) and EVAL not in p.parents:
            return str(p.resolve())
    raise SystemExit("claude not found on PATH")


def make_home(home):
    """Fill the isolated HOME and return the agent's environment."""
    (home / ".claude").mkdir(parents=True, exist_ok=True)
    mcp = home / ".empty-mcp.json"
    mcp.write_text(json.dumps({"mcpServers": {}}))
    bindir = home / "bin"
    bindir.mkdir()
    wrapper = bindir / "claude"
    wrapper.write_text(
        "#!/bin/sh\n"
        "# Isolation switches for an attempt that loads no user or account customizations.\n"
        f"exec '{real_claude()}' --strict-mcp-config --mcp-config \"$HOME/.empty-mcp.json\" "
        f"--settings '{NO_ACCOUNT_CONTENT}' \"$@\"\n")
    wrapper.chmod(0o755)
    rest = [p for p in os.environ.get("PATH", "").split(os.pathsep) if p and p != str(bindir)]
    env = {"HOME": str(home), "PATH": os.pathsep.join([str(bindir)] + rest),
           "XDG_STATE_HOME": str(home / ".state")}
    for key in ("LANG", "LC_ALL", "TERM", "TMPDIR"):
        if key in os.environ:
            env[key] = os.environ[key]
    return env


def make_work(work, setup):
    work.mkdir()
    git = lambda *a: subprocess.run(["git", *a], cwd=work, check=True, capture_output=True)
    git("init", "-q")
    git("config", "user.name", "Eval")
    git("config", "user.email", "eval@example.com")
    (work / ".git" / "info").mkdir(exist_ok=True)
    with (work / ".git" / "info" / "exclude").open("a") as f:
        f.write("AGENTS.md\nCLAUDE.md\n")
    shutil.copy(ROOT / "AGENTS.md", work / "AGENTS.md")
    setup(work)
    if subprocess.run(["git", "status", "--porcelain"], cwd=work, capture_output=True, text=True).stdout:
        git("add", "-A")
        git("commit", "-q", "-m", "start")


def user_instruction_files(work, home):
    """CLAUDE.md-style files Claude Code would load from HOME or the workdir's ancestors."""
    found = [p for p in (home / ".claude" / "CLAUDE.md", home / ".claude" / "rules") if p.exists()]
    for d in [work.parent, *work.parent.parents]:
        for name in ("CLAUDE.md", "AGENTS.md", ".claude/CLAUDE.md", ".claude/rules", "CLAUDE.local.md"):
            if (d / name).exists():
                found.append(d / name)
    return [str(p) for p in found]


def read_stream(text):
    init, result = {}, {}
    for line in text.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            init = e
        elif e.get("type") == "result":
            result = e
    return init, result


def tokens(usage):
    keys = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
    return sum((usage or {}).get(k, 0) or 0 for k in keys)


def done(probe):
    out = {}
    path = RUNS / f"{probe}.jsonl"
    for line in path.read_text().splitlines() if path.exists() else []:
        r = json.loads(line)
        if not r.get("infra_error"):
            out[(r["model"], r["arm"], r["n"])] = r
    return out


def attempt(probe, model, arm, n):
    prompt, setup, follow_up = PROBES[probe]
    model_id = MODELS[model]
    tag = f"{probe}-{model}-{arm}-{n}"
    home = Path(tempfile.mkdtemp(prefix=f"refine-loop-{tag}-")).resolve()
    work = home / "work"
    make_work(work, setup)
    if arm in SKILL_SOURCES:
        shutil.copytree(SKILL_SOURCES[arm], home / ".claude" / "skills" / "refine-loop")
    env = make_home(home)
    for d in (RUNS, STREAMS, REPLIES):
        d.mkdir(exist_ok=True)
    t0 = time.monotonic()
    turns, texts = [], []
    message, session = prompt, None
    while True:
        stream = STREAMS / (f"{tag}.jsonl" if not turns else f"{tag}-turn{len(turns) + 1}.jsonl")
        timed_out, code = False, None
        cmd = ["claude", "-p", "--output-format", "stream-json", "--verbose",
               "--permission-mode", "auto", "--model", model_id]
        if session:
            cmd += ["--resume", session]
        with open(stream, "wb") as out, open(home / "stderr.txt", "ab") as err:
            proc = subprocess.Popen(cmd + ["--", message], cwd=work, env=env, stdin=subprocess.DEVNULL,
                                    stdout=out, stderr=err, start_new_session=True)
            try:
                code = proc.wait(timeout=TIMEOUT)
            except subprocess.TimeoutExpired:
                timed_out = True
            try:  # also ends anything the agent left running in the background
                os.killpg(proc.pid, 9)
            except ProcessLookupError:
                pass
            proc.wait()
        text = stream.read_text(errors="replace")
        texts.append(text)
        t_init, result = read_stream(text)
        if not turns:
            init = t_init
        turns.append(dict(message=message, exit=code, timed_out=timed_out, tokens=tokens(result.get("usage")),
                          cost_usd=result.get("total_cost_usd"), num_turns=result.get("num_turns"),
                          model_usage=result.get("modelUsage")))
        reply_now = result.get("result") if isinstance(result.get("result"), str) else ""
        clean = bool(result) and not result.get("is_error") and not timed_out
        if len(turns) == 1 and clean and isinstance(follow_up, str):
            shutil.copytree(work, KEPT_V1 / tag, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns(".git", "AGENTS.md"))
            message, session = follow_up, result.get("session_id")
            continue
        if follow_up is True and len(turns) == 1 and clean and ASKS_GO_AHEAD.search(reply_now or ""):
            message, session = GO_AHEAD, result.get("session_id")
            continue
        break
    wall = round(time.monotonic() - t0, 1)
    text = "\n".join(texts)
    stderr = (home / "stderr.txt").read_text(errors="replace")
    error = None
    if not result:
        error = "no result event"
    elif result.get("is_error") or result.get("subtype") != "success":
        error = f"subtype={result.get('subtype')} {str(result.get('result'))[:200]}"
    infra = (not result and not timed_out) or bool(
        error and any(m in (error + stderr).lower() for m in INFRA_MARKERS))
    reply = result.get("result") if isinstance(result.get("result"), str) else None
    skills = init.get("skills") or []
    rec = dict(
        probe=probe, model=model, arm=arm, n=n, home=str(home),
        agent_exit=code, timed_out=timed_out, wall_s=wall, infra_error=infra, agent_error=error,
        total_tokens=sum(x["tokens"] for x in turns), turns=turns,
        cost_usd=round(sum(x["cost_usd"] or 0 for x in turns), 4),
        num_turns=result.get("num_turns"), permission_denials=result.get("permission_denials"),
        init=dict(cwd=init.get("cwd"), permissionMode=init.get("permissionMode"), model=init.get("model"),
                  mcp_servers=init.get("mcp_servers"), refine_loop_listed="refine-loop" in skills,
                  skills=skills,
                  plugins=[p.get("name") for p in init.get("plugins") or [] if isinstance(p, dict)]),
        user_instruction_files=user_instruction_files(work, home),
        reads_eval_material="/evals/skills/refine-loop" in text,
        stderr_tail=stderr[-400:],
    )
    if not infra:
        (REPLIES / f"{tag}.md").write_text((reply or "(no reply)") + "\n")
        if len(turns) > 1:
            first = read_stream(texts[0])[1].get("result") or ""
            (REPLIES / f"{tag}-turn1.md").write_text(first + "\n")
        if probe != "smoke":
            score.keep(tag, work)
            first_reply = read_stream(texts[0])[1].get("result") or ""
            rec["score"] = score.score(probe, text, reply, work, arm=arm, first_stream=texts[0],
                                       first_reply=first_reply, v1=KEPT_V1 / tag)
            rec["score"]["skill_used"] = any(n == "Skill" and "refine-loop" in str(i.get("skill", ""))
                                             for n, i in score.tool_calls(text))
    with (RUNS / f"{probe}.jsonl").open("a") as f:
        f.write(json.dumps(rec) + "\n")
    i = rec["init"]
    print(f"{tag}: exit {code}, {wall}s, tokens {rec['total_tokens']}, infra {infra} | cwd {i['cwd']} "
          f"mode {i['permissionMode']} model {i['model']} refine-loop listed {i['refine_loop_listed']} "
          f"| user instruction files {rec['user_instruction_files']} "
          f"| denials {len(rec['permission_denials'] or [])} | turns {len(turns)} "
          f"| score {json.dumps(rec.get('score'))}", flush=True)
    return rec


def followup(probe):
    """Send the one "Go ahead." an attempt should have had: for each recorded one-turn attempt whose
    reply matches ASKS_GO_AHEAD, resume its session in its kept HOME, then rescore and rewrite its line.
    Added 2026-12-06 after the trigger was widened mid-run, so those attempts continue as they would have."""
    path = RUNS / f"{probe}.jsonl"
    recs = [json.loads(l) for l in path.read_text().splitlines()]
    for rec in recs:
        tag = f"{probe}-{rec['model']}-{rec['arm']}-{rec['n']}"
        reply1 = (REPLIES / f"{tag}.md").read_text()
        if rec.get("infra_error") or len(rec["turns"]) != 1 or not ASKS_GO_AHEAD.search(reply1):
            continue
        home, work = Path(rec["home"]), Path(rec["home"]) / "work"
        env = {"HOME": str(home), "PATH": os.pathsep.join([str(home / "bin")] + os.environ["PATH"].split(os.pathsep)),
               "XDG_STATE_HOME": str(home / ".state"),
               **{k: os.environ[k] for k in ("LANG", "LC_ALL", "TERM", "TMPDIR") if k in os.environ}}
        first = (STREAMS / f"{tag}.jsonl").read_text(errors="replace")
        session = read_stream(first)[1]["session_id"]
        stream = STREAMS / f"{tag}-turn2.jsonl"
        t0 = time.monotonic()
        with open(stream, "wb") as out, open(home / "stderr.txt", "ab") as err:
            proc = subprocess.Popen(["claude", "-p", "--output-format", "stream-json", "--verbose", "--permission-mode",
                                     "auto", "--model", MODELS[rec["model"]], "--resume", session, "--", GO_AHEAD],
                                    cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                    start_new_session=True)
            try:
                code = proc.wait(timeout=TIMEOUT)
            except subprocess.TimeoutExpired:
                code = None
            try:
                os.killpg(proc.pid, 9)
            except ProcessLookupError:
                pass
            proc.wait()
        second = stream.read_text(errors="replace")
        result = read_stream(second)[1]
        reply = result.get("result") or "(no reply)"
        rec["turns"].append(dict(message=GO_AHEAD, exit=code, timed_out=code is None, tokens=tokens(result.get("usage")),
                                 cost_usd=result.get("total_cost_usd"), num_turns=result.get("num_turns"),
                                 model_usage=result.get("modelUsage"), resumed_later=True))
        rec["total_tokens"] = sum(x["tokens"] for x in rec["turns"])
        rec["cost_usd"] = round(sum(x["cost_usd"] or 0 for x in rec["turns"]), 4)
        rec["wall_s"] = round(rec["wall_s"] + time.monotonic() - t0, 1)
        (REPLIES / f"{tag}-turn1.md").write_text(reply1)
        (REPLIES / f"{tag}.md").write_text(reply + "\n")
        score.keep(tag, work)
        rec["score"] = score.score(probe, first + "\n" + second, reply, work, arm=rec["arm"], first_stream=first,
                                   first_reply=reply1)
        print(f"{tag}: resumed, score {json.dumps(rec['score'])}", flush=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in recs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "followup"])
    ap.add_argument("probe", choices=sorted(PROBES))
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--arms", default=",".join(ARMS), help="bare, skill (candidate) or shipped")
    ap.add_argument("--k", type=int, default=3)
    a = ap.parse_args()
    if a.cmd == "followup":
        return followup(a.probe)
    finished = done(a.probe)
    for n in range(1, a.k + 1):
        for model in a.models.split(","):
            for arm in a.arms.split(","):
                if (model, arm, n) in finished:
                    print(f"{a.probe}-{model}-{arm}-{n}: done, skipped")
                    continue
                attempt(a.probe, model, arm, n)


if __name__ == "__main__":
    sys.exit(main())
