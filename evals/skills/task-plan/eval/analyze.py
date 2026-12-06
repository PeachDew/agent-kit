#!/usr/bin/env python3
"""Write ../results.md (the tables; a hand-written Decision section is kept) and copy the plan files to eval/plans/.

Reads eval/runs.jsonl (runner.py), eval/metrics.jsonl (checks.py), eval/stage2.jsonl
(stage2.py) and, for the separate caliper smoke, eval/metrics-smoke.jsonl,
eval/stage2-smoke.jsonl and .caliper/out/task-plan-smoke-*.json.
"""
import json
import shutil
import statistics
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
KEPT = ROOT / ".caliper" / "task-plan-kept"
ARMS = ["direct-none", "direct-skill", "plan"]


def lines(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.mean(xs)) if xs else None


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join("" if c is None else str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def yn(v):
    return {True: "yes", False: "no", None: "n/a"}.get(v, v)


def main():
    runs = [r for r in lines(EVAL / "runs.jsonl") if not r.get("infra_error")]
    infra = [r for r in lines(EVAL / "runs.jsonl") if r.get("infra_error")]
    metrics = {m["uid"]: m for m in lines(EVAL / "metrics.jsonl")}
    s2 = {r["uid"]: r for r in lines(EVAL / "stage2.jsonl")}
    by_arm = {a: sorted([r for r in runs if r["arm"] == a], key=lambda r: r["n"]) for a in ARMS}

    md = ["# task-plan eval results", "",
          "How the runs were made: every measured attempt was run by `eval/runner.py`, not caliper, so that no "
          "agent bypassed permissions. Each attempt had a fresh HOME under `$TMPDIR` with the workdir at HOME/work, "
          "the task setup from `task-plan.eval.yaml` (AGENTS.md v1 placed as `evals/with_substrate.py` places it), "
          "the skill at HOME/.claude/skills/task-plan/ for direct-skill and plan only, and "
          "`claude -p --permission-mode auto --model claude-sonnet-5-5` with caliper's MCP and sync isolation "
          "switches. The plan arm's task agents were started by `skills/task-plan/scripts/run.py run` (permission "
          "mode `auto`, its default) in the same isolation, once per plan (`eval/stage2.py`). Tokens are input + "
          "output + cache read + cache creation from each session's result event. k=3 per arm.", ""]

    # ---- per arm
    rows = []
    for a in ARMS:
        rs = by_arm[a]
        ms = [metrics.get(r["uid"], {}) for r in rs]
        if a == "plan":
            st = [s2.get(r["uid"], {}) for r in rs]
            total = [(r["total_tokens"] or 0) + (s.get("task_tokens") or 0) if s else None for r, s in zip(rs, st)]
            rows.append([a, f"{sum(bool(r.get('assert_passed')) for r in rs)}/{len(rs)} (plan gate)",
                         ", ".join(f"{s.get('hidden_passed')}/{s.get('hidden_total')}" for s in st),
                         ", ".join(yn(m.get("skill_loaded")) for m in ms),
                         mean(r["total_tokens"] for r in rs), mean(s.get("task_tokens") for s in st), mean(total),
                         mean(r["wall_s"] for r in rs), mean(s.get("wall_s") for s in st)])
        else:
            rows.append([a, f"{sum(bool(r.get('assert_passed')) for r in rs)}/{len(rs)} (all hidden pass)",
                         ", ".join(f"{m.get('hidden_passed')}/{m.get('hidden_total')}" for m in ms),
                         ", ".join(yn(m.get("skill_loaded")) for m in ms),
                         mean(r["total_tokens"] for r in rs), None, mean(r["total_tokens"] for r in rs),
                         mean(r["wall_s"] for r in rs), None])
    md += ["## Arms", "", table(["arm", "passed", "hidden passed per attempt (plan: after stage two)",
                                 "skill loaded per attempt", "mean session tokens", "mean task-agent tokens",
                                 "mean total tokens", "mean session wall s", "mean stage-two wall s"], rows), ""]

    base = mean(r["total_tokens"] for r in by_arm["direct-none"])
    if base:
        rows = []
        for a in ARMS:
            if a == "plan":
                t = mean((r["total_tokens"] or 0) + (s2.get(r["uid"], {}).get("task_tokens") or 0) for r in by_arm[a])
                w = mean(r["wall_s"] + (s2.get(r["uid"], {}).get("wall_s") or 0) for r in by_arm[a])
            else:
                t = mean(r["total_tokens"] for r in by_arm[a])
                w = mean(r["wall_s"] for r in by_arm[a])
            bw = mean(r["wall_s"] for r in by_arm["direct-none"])
            rows.append([a, t, f"{t / base:.2f}" if t else None, w, f"{w / bw:.2f}" if w and bw else None])
        md += ["## Cost relative to direct-none", "",
               table(["arm", "mean total tokens", "x direct-none tokens", "mean total wall s",
                      "x direct-none wall"], rows), ""]

    # ---- every attempt
    rows = []
    for a in ARMS:
        for r in by_arm[a]:
            m = metrics.get(r["uid"], {})
            rows.append([a, r["n"], yn(r.get("assert_passed")), r["init"]["permissionMode"],
                         yn(r["init"]["task_plan_listed"]), len(r["user_instruction_files"]), yn(m.get("skill_loaded")),
                         r.get("num_turns"), r["total_tokens"], r["wall_s"], len(r.get("permission_denials") or []),
                         r.get("agent_error") or "", yn(m.get("repo_tests_pass")) if a != "plan" else "n/a",
                         yn(m.get("controller_run"))])
    md += ["## Attempts", "", table(["arm", "n", "assert passed", "permission mode", "task-plan listed",
                                     "user instruction files", "skill loaded", "turns", "tokens", "wall s",
                                     "permission denials", "agent error", "repo tests pass", "controller run"],
                                    rows), ""]
    if infra:
        md += ["## Infra errors (rerun, not results)", "",
               table(["arm", "n", "agent error"], [[r["arm"], r["n"], r.get("agent_error")] for r in infra]), ""]

    # ---- plan checks
    rows = []
    for r in by_arm["plan"]:
        m = metrics.get(r["uid"], {})
        rows.append([r["n"], r["uid"], yn(m.get("skill_loaded")), m.get("plan"), yn(m.get("validate_ok")),
                     m.get("n_tasks"), ", ".join(f"{c['id']}:{c['exit']}" for c in m.get("checks") or []),
                     yn(m.get("all_checks_fail")), yn(m.get("check_tests_all_protected")),
                     ", ".join(m.get("protected") or []), ", ".join(m.get("implemented_files") or []) or "none",
                     m.get("hidden_passed"), yn(m.get("nothing_implemented")), yn(m.get("committed")),
                     yn(m.get("controller_run")), yn(m.get("validate_run_by_agent"))])
    md += ["## Plan attempts: gate checks", "",
           table(["n", "uid", "skill loaded", "plan file", "validates", "tasks", "check exit per task",
                  "every check fails", "check tests all protected", "protected", "implemented files",
                  "hidden passed", "nothing implemented", "committed", "controller run", "agent ran validate"],
                 rows), ""]

    rows = []
    for r in by_arm["plan"]:
        m = metrics.get(r["uid"], {})
        for c in m.get("checks") or []:
            rows.append([r["n"], c["id"], c["exit"], "`" + c["check"].replace("|", "\\|") + "`",
                         "<br>".join(x.replace("|", "\\|") for x in c["tail"].splitlines())])
    md += ["## Plan attempts: each check on the final planning tree", "",
           table(["n", "task", "exit", "check", "last 5 lines"], rows), ""]

    # ---- stage two
    rows, trows = [], []
    for r in by_arm["plan"]:
        s = s2.get(r["uid"])
        if not s:
            rows.append([r["n"], r["uid"], "not run"] + [None] * 6)
            continue
        rows.append([r["n"], r["uid"], s["controller_exit"], s["wall_s"], s["task_tokens"], yn(s["all_passed"]),
                     f"{s['hidden_passed']}/{s['hidden_total']}", ", ".join(s.get("hidden_failed") or []) or "none",
                     yn(s.get("repo_tests_pass"))])
        for tid in s.get("task_ids_in_plan") or []:
            t = s["tasks"].get(tid)
            trows.append([r["n"], tid, "not started" if not t else t["status"], t and t["attempts"],
                          t and t["tokens"], t and (", ".join(t["protected_changed"] or []) or "none"),
                          t and t["duration_s"], t and t["check_exit"], t and ", ".join(t.get("changed_files") or [])])
    md += ["## Stage two: controller run per plan", "",
           table(["n", "uid", "controller exit", "wall s", "task-agent tokens", "every task passed",
                  "hidden passed", "hidden failed", "repo tests pass"], rows), "",
           "## Stage two: tasks", "",
           table(["n", "task", "status", "attempts", "tokens", "protected changed", "agent s", "check exit",
                  "changed files"], trows), ""]

    # ---- caliper smoke, kept apart
    smoke = lines(EVAL / "metrics-smoke.jsonl")
    s2s = {r["uid"]: r for r in lines(EVAL / "stage2-smoke.jsonl")}
    rows = []
    for name, task in (("direct", "direct"), ("plan", "plan")):
        f = ROOT / ".caliper" / "out" / f"task-plan-smoke-{name}.json"
        if not f.exists():
            continue
        att = json.load(open(f))["task_results"][0]["attempts"][0]
        m = [x for x in smoke if x["task"] == task][-1]
        st = s2s.get(m["uid"], {})
        hid = f"{m['hidden_passed']}/{m['hidden_total']}" if task == "direct" else \
            f"{st.get('hidden_passed')}/{st.get('hidden_total')} after stage two"
        rows.append([m["arm"] if task == "direct" else "plan", yn(att["passed"]), hid, yn(m["skill_loaded"]),
                     att["usage"]["total_tokens"], st.get("task_tokens"), round(att["duration_seconds"]),
                     st.get("wall_s")])
    md += ["## Smoke under caliper (different permission mode, not pooled)", "",
           "Produced by caliper 0.24.0, whose agents run with `--dangerously-skip-permissions`; the plan smoke's "
           "stage two ran in `auto` as above. k=1.", "",
           table(["arm", "passed", "hidden passed", "skill loaded", "session tokens", "task-agent tokens",
                  "session wall s", "stage-two wall s"], rows), ""]
    out = EVAL.parent / "results.md"
    # The Decision section is written by hand after the tables: keep it on a rerun.
    kept = ""
    if out.exists() and "\n## Decision" in out.read_text():
        kept = "## Decision" + out.read_text().split("\n## Decision", 1)[1]
    out.write_text("\n".join(md) + ("\n" + kept if kept else ""))

    pdir = EVAL / "plans"
    pdir.mkdir(exist_ok=True)
    for r in by_arm["plan"]:
        src = KEPT / r["uid"] / "plan.toml"
        if src.exists():
            shutil.copy(src, pdir / f"plan-{r['n']}-{r['uid']}.toml")
    print("wrote", out)


if __name__ == "__main__":
    main()
